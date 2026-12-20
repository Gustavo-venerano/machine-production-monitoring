
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Monitoramento de Produção",
    page_icon="🏭",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "machines.csv"


# ==========================================
# IDENTIDADE VISUAL
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #f3f6f9;
    }

    [data-testid="stSidebar"] {
        background-color: #102b46;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .main-title {
        background: linear-gradient(100deg, #102b46, #176b87);
        padding: 28px;
        border-radius: 12px;
        color: white;
        margin-bottom: 25px;
    }

    .main-title h1 {
        color: white;
        margin: 0;
        font-size: 30px;
    }

    .main-title p {
        color: #dceaf1;
        margin: 8px 0 0 0;
    }

    .machine-card {
        background: white;
        border-left: 5px solid #159b72;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    .machine-name {
        color: #102b46;
        font-size: 20px;
        font-weight: bold;
    }

    .machine-product {
        color: #667788;
        font-size: 14px;
        margin-bottom: 12px;
    }

    .status {
        font-weight: bold;
        color: #159b72;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 16px;
        border-radius: 10px;
        border-bottom: 3px solid #159b72;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }

    h2, h3 {
        color: #102b46;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# CARREGAMENTO DOS DADOS
# ==========================================

@st.cache_data
def load_data(file_modified):
    return pd.read_csv(DATA_FILE)


if not DATA_FILE.exists():
    st.error("Arquivo machines.csv não encontrado.")
    st.info("Verifique se ele está dentro da pasta data.")
    st.stop()

try:
    df = load_data(DATA_FILE.stat().st_mtime)
except Exception as error:
    st.error(f"Erro ao carregar os dados: {error}")
    st.stop()


# ==========================================
# VALIDAÇÃO E TRATAMENTO
# ==========================================

required_columns = [
    "machine",
    "status",
    "product",
    "parts_produced",
    "production_hours",
    "other_hours",
    "last_operator",
    "last_update"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "Existem colunas ausentes no arquivo CSV: "
        + ", ".join(missing_columns)
    )
    st.stop()

for column in ["parts_produced", "production_hours", "other_hours"]:
    df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

df["status"] = df["status"].fillna("Não informado").astype(str)
df["machine"] = df["machine"].fillna("Máquina não identificada").astype(str)
df["product"] = df["product"].fillna("Não informado").astype(str)


# ==========================================
# CABEÇALHO
# ==========================================

st.markdown("""
<div class="main-title">
    <h1>🏭 Monitoramento de Produção</h1>
    <p>Painel de acompanhamento operacional das máquinas</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Projeto demonstrativo de portfólio com dados fictícios. "
    "Identidade visual inspirada em azul e verde. "
    "Não é um sistema oficial da Wheaton."
)


# ==========================================
# FILTROS
# ==========================================

st.sidebar.title("CONTROLE DE PRODUÇÃO")
st.sidebar.markdown("---")

statuses = sorted(df["status"].unique().tolist())

selected_status = st.sidebar.multiselect(
    "Status das máquinas",
    options=statuses,
    default=statuses
)

search = st.sidebar.text_input(
    "Pesquisar máquina ou produto"
)

filtered_df = df[df["status"].isin(selected_status)]

if search:
    filtered_df = filtered_df[
        filtered_df["machine"].str.contains(
            search, case=False, na=False
        )
        |
        filtered_df["product"].str.contains(
            search, case=False, na=False
        )
    ]

if filtered_df.empty:
    st.warning("Nenhuma máquina encontrada com os filtros selecionados.")
    st.stop()


# ==========================================
# INDICADORES
# ==========================================

total_machines = len(filtered_df)

production_df = filtered_df[
    filtered_df["status"].str.contains(
        "produção", case=False, na=False
    )
]

machines_producing = len(production_df)

total_parts = filtered_df["parts_produced"].sum()
production_hours = filtered_df["production_hours"].sum()
other_hours = filtered_df["other_hours"].sum()

machines_stopped = total_machines - machines_producing

st.subheader("Indicadores gerais")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Máquinas exibidas",
    f"{total_machines}"
)

col2.metric(
    "Máquinas em produção",
    f"{machines_producing}"
)

col3.metric(
    "Máquinas fora de produção",
    f"{machines_stopped}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Peças produzidas",
    f"{total_parts:,.0f}".replace(",", ".")
)

col5.metric(
    "Horas em produção",
    f"{production_hours:.1f} h"
)

col6.metric(
    "Horas em outros status",
    f"{other_hours:.1f} h"
)


# ==========================================
# GRÁFICOS
# ==========================================

st.markdown("---")
st.subheader("Análise da produção")

chart1, chart2 = st.columns(2)

with chart1:
    status_count = (
        filtered_df["status"]
        .value_counts()
        .reset_index()
    )

    status_count.columns = ["Status", "Quantidade"]

    fig_status = px.pie(
        status_count,
        names="Status",
        values="Quantidade",
        hole=0.55,
        title="Distribuição das máquinas por status"
    )

    fig_status.update_layout(
        legend_title="Status",
        margin=dict(t=50, b=10, l=10, r=10)
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

with chart2:
    production_chart = filtered_df.sort_values(
        "parts_produced",
        ascending=True
    )

    fig_production = px.bar(
        production_chart,
        x="parts_produced",
        y="machine",
        orientation="h",
        title="Quantidade de peças por máquina",
        labels={
            "parts_produced": "Peças produzidas",
            "machine": "Máquina"
        },
        color_discrete_sequence=["#159b72"]
    )

    fig_production.update_layout(
        margin=dict(t=50, b=10, l=10, r=10)
    )

    st.plotly_chart(
        fig_production,
        use_container_width=True
    )


# ==========================================
# ACOMPANHAMENTO INDIVIDUAL
# ==========================================

st.markdown("---")
st.subheader("Acompanhamento das máquinas")

for _, machine in filtered_df.iterrows():

    st.markdown(f"""
    <div class="machine-card">
        <div class="machine-name">
            🏭 {machine['machine']}
        </div>
        <div class="machine-product">
            Produto: {machine['product']}
        </div>
        <div class="status">
            Status: {machine['status']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    a, b, c, d = st.columns(4)

    a.metric(
        "Peças produzidas",
        f"{machine['parts_produced']:,.0f}".replace(",", ".")
    )

    b.metric(
        "Horas em produção",
        f"{machine['production_hours']:.1f} h"
    )

    c.metric(
        "Horas em outros status",
        f"{machine['other_hours']:.1f} h"
    )

    d.metric(
        "Último operador",
        str(machine["last_operator"])
    )

    st.caption(f"Última atualização: {machine['last_update']}")


# ==========================================
# TABELA DETALHADA
# ==========================================

st.markdown("---")

with st.expander("Consultar tabela completa de dados"):

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# RODAPÉ
# ==========================================

st.markdown("---")

st.caption(
    "Painel de Monitoramento de Produção | "
    "Projeto independente de demonstração"
)
