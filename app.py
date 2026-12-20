
from pathlib import Path
import html

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Monitoramento da Produção",
    page_icon="🏭",
    layout="wide"
)


# ==========================================
# IDENTIDADE VISUAL
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fa;
    }

    h1, h2, h3, h4, p, label, span {
        color: #102b46;
    }

    h1 {
        font-weight: 800 !important;
    }

    .main-title {
        color: #102b46;
        font-size: 32px;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        color: #52677d;
        font-size: 15px;
        margin-top: 5px;
    }

    .section-title {
        color: #102b46;
        font-size: 21px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    .machine-card {
        background-color: #ffffff;
        border-left: 5px solid #087c68;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 15px;
        box-shadow: 0 2px 8px rgba(16, 43, 70, 0.08);
    }

    .machine-name {
        color: #102b46;
        font-size: 19px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .machine-info {
        color: #34495e;
        font-size: 14px;
        margin-bottom: 7px;
    }

    .machine-status {
        display: inline-block;
        background-color: #e5f3ef;
        color: #087c68;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: 700;
        font-size: 12px;
        margin-bottom: 10px;
    }

    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e0e7ef;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(16, 43, 70, 0.05);
    }

    div[data-testid="stMetricLabel"] {
        color: #52677d !important;
    }

    div[data-testid="stMetricValue"] {
        color: #102b46 !important;
        font-weight: 800;
    }

    .footer {
        text-align: center;
        color: #718096;
        font-size: 12px;
        margin-top: 35px;
        padding: 15px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# CARREGAMENTO DOS DADOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "machines.csv"

if not DATA_FILE.exists():
    st.error("Arquivo machines.csv não encontrado na pasta data.")
    st.stop()

df = pd.read_csv(DATA_FILE)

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
        "Estão faltando colunas no arquivo CSV: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ==========================================
# TRATAMENTO DOS DADOS
# ==========================================

for column in ["parts_produced", "production_hours", "other_hours"]:
    df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

df["machine"] = df["machine"].astype(str)
df["status"] = df["status"].fillna("Não informado").astype(str)
df["product"] = df["product"].fillna("Não informado").astype(str)
df["last_operator"] = df["last_operator"].fillna("Não informado").astype(str)

df["last_update"] = df["last_update"].fillna("Não informado").astype(str)


# ==========================================
# CABEÇALHO
# ==========================================

st.markdown(
    '<div class="main-title">🏭 Monitoramento da Produção</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Painel de acompanhamento operacional e indicadores de produção'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# FILTROS
# ==========================================

st.markdown(
    '<div class="section-title">Filtros de acompanhamento</div>',
    unsafe_allow_html=True
)

col_filter1, col_filter2, col_filter3 = st.columns(3)

with col_filter1:
    status_options = ["Todos"] + sorted(df["status"].unique().tolist())

    selected_status = st.selectbox(
        "Status da máquina",
        status_options
    )

with col_filter2:
    machine_options = ["Todas"] + sorted(df["machine"].unique().tolist())

    selected_machine = st.selectbox(
        "Máquina",
        machine_options
    )

with col_filter3:
    search_product = st.text_input(
        "Pesquisar produto",
        placeholder="Digite o nome do produto..."
    )


# ==========================================
# APLICAÇÃO DOS FILTROS
# ==========================================

filtered_df = df.copy()

if selected_status != "Todos":
    filtered_df = filtered_df[
        filtered_df["status"] == selected_status
    ]

if selected_machine != "Todas":
    filtered_df = filtered_df[
        filtered_df["machine"] == selected_machine
    ]

if search_product:
    filtered_df = filtered_df[
        filtered_df["product"].str.contains(
            search_product,
            case=False,
            na=False
        )
    ]


if filtered_df.empty:
    st.warning("Nenhuma informação encontrada para os filtros selecionados.")
    st.stop()


# ==========================================
# INDICADORES GERAIS
# ==========================================

st.markdown(
    '<div class="section-title">Indicadores gerais</div>',
    unsafe_allow_html=True
)

total_machines = filtered_df["machine"].nunique()

total_parts = filtered_df["parts_produced"].sum()

total_production_hours = filtered_df["production_hours"].sum()

total_other_hours = filtered_df["other_hours"].sum()

machines_in_production = filtered_df[
    filtered_df["status"].str.contains(
        "produção|producao|producing",
        case=False,
        na=False
    )
]["machine"].nunique()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Máquinas monitoradas",
    f"{total_machines}"
)

col2.metric(
    "Em produção",
    f"{machines_in_production}"
)

col3.metric(
    "Peças produzidas",
    f"{total_parts:,.0f}".replace(",", ".")
)

col4.metric(
    "Horas de produção",
    f"{total_production_hours:.1f} h"
)

col5.metric(
    "Outras horas",
    f"{total_other_hours:.1f} h"
)


# ==========================================
# ANÁLISE DA PRODUÇÃO
# ==========================================

st.markdown(
    '<div class="section-title">Análise da produção</div>',
    unsafe_allow_html=True
)

chart_col1, chart_col2 = st.columns(2)


with chart_col1:
    status_data = (
        filtered_df.groupby("status")["machine"]
        .nunique()
        .reset_index()
    )

    status_data.columns = ["Status", "Quantidade"]

    fig_status = px.pie(
        status_data,
        names="Status",
        values="Quantidade",
        title="Distribuição das máquinas por status",
        hole=0.45,
        template="plotly_white"
    )

    fig_status.update_layout(
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font_color="#102b46",
        legend_title_text="Status"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )


with chart_col2:
    production_data = (
        filtered_df.groupby("machine")["parts_produced"]
        .sum()
        .reset_index()
        .sort_values("parts_produced", ascending=False)
    )

    production_data["Máquina"] = production_data["machine"].str.replace(
        "MACHINE",
        "MÁQUINA",
        regex=False
    )

    fig_production = px.bar(
        production_data,
        x="Máquina",
        y="parts_produced",
        title="Quantidade de peças por máquina",
        labels={
            "parts_produced": "Peças produzidas",
            "Máquina": "Máquina"
        },
        template="plotly_white",
        text_auto=True
    )

    fig_production.update_traces(
        marker_color="#087c68"
    )

    fig_production.update_layout(
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font_color="#102b46",
        xaxis_title="Máquina",
        yaxis_title="Quantidade de peças"
    )

    st.plotly_chart(
        fig_production,
        use_container_width=True
    )


# ==========================================
# ACOMPANHAMENTO INDIVIDUAL DAS MÁQUINAS
# ==========================================

st.markdown(
    '<div class="section-title">'
    'Acompanhamento individual das máquinas'
    '</div>',
    unsafe_allow_html=True
)

machine_columns = st.columns(3)

for index, (_, machine) in enumerate(filtered_df.iterrows()):

    machine_name = str(machine["machine"]).replace(
        "MACHINE",
        "MÁQUINA"
    )

    status = html.escape(str(machine["status"]))
    product = html.escape(str(machine["product"]))
    operator = html.escape(str(machine["last_operator"]))
    last_update = html.escape(str(machine["last_update"]))

    machine_card = f"""
    <div class="machine-card">

        <div class="machine-name">
            🏭 {html.escape(machine_name)}
        </div>

        <div class="machine-status">
            {status}
        </div>

        <div class="machine-info">
            <b>Produto:</b> {product}
        </div>

        <div class="machine-info">
            <b>Peças produzidas:</b> {machine["parts_produced"]:,.0f}
        </div>

        <div class="machine-info">
            <b>Horas de produção:</b> {machine["production_hours"]:.1f} h
        </div>

        <div class="machine-info">
            <b>Outras horas:</b> {machine["other_hours"]:.1f} h
        </div>

        <div class="machine-info">
            <b>Último operador:</b> {operator}
        </div>

        <div class="machine-info">
            <b>Última atualização:</b> {last_update}
        </div>

    </div>
    """

    with machine_columns[index % 3]:
        st.markdown(
            machine_card,
            unsafe_allow_html=True
        )


# ==========================================
# TABELA DE DADOS
# ==========================================

st.markdown(
    '<div class="section-title">Tabela de acompanhamento</div>',
    unsafe_allow_html=True
)

table_df = filtered_df.copy()

table_df["machine"] = table_df["machine"].str.replace(
    "MACHINE",
    "MÁQUINA",
    regex=False
)

table_df = table_df.rename(columns={
    "machine": "Máquina",
    "status": "Status",
    "product": "Produto",
    "parts_produced": "Peças produzidas",
    "production_hours": "Horas de produção",
    "other_hours": "Outras horas",
    "last_operator": "Último operador",
    "last_update": "Última atualização"
})

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# RODAPÉ
# ==========================================

st.markdown("""
<div class="footer">
    Projeto independente de portfólio desenvolvido com Python,
    Streamlit, Pandas e Plotly.<br>
    Dados fictícios utilizados exclusivamente para demonstração.
    Não representa um sistema oficial da Wheaton.
</div>
""", unsafe_allow_html=True)

