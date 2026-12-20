
from pathlib import Path
import unicodedata
import html

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURAÇÃO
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

COLORS = {
    "navy": "#102b46",
    "blue": "#176b87",
    "green": "#159b72",
    "yellow": "#F1C40F",
    "red": "#E74C3C",
    "orange": "#E67E22",
    "purple": "#8E44AD",
    "light_blue": "#3498DB",
    "gray": "#64748b"
}


# ==========================================
# IDENTIFICAÇÃO DOS STATUS
# ==========================================

def normalize_text(value):
    text = str(value).strip().lower()
    text = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in text
        if not unicodedata.combining(char)
    )


def get_status_color(status):

    status = normalize_text(status)

    if "manutencao" in status:
        return COLORS["red"]

    elif "aguardando" in status:
        return COLORS["orange"]

    elif "retrabalho" in status:
        return COLORS["purple"]

    elif "setup" in status or "preparacao" in status:
        return COLORS["yellow"]

    elif "sem planejamento" in status or "sem programacao" in status:
        return COLORS["light_blue"]

    elif "terceirizacao" in status:
        return COLORS["blue"]

    elif "cancelado" in status:
        return COLORS["red"]

    elif "entregue" in status:
        return COLORS["green"]

    elif "producao" in status:
        return COLORS["green"]

    return COLORS["gray"]


# ==========================================
# ESTILO DA APLICAÇÃO
# ==========================================

st.markdown("""
<style>

    .stApp {
        background-color: #f3f6f9 !important;
        color: #102b46 !important;
    }

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6 {
        color: #102b46 !important;
    }

    .stApp p,
    .stApp label {
        color: #18324a !important;
    }

    [data-testid="stSidebar"] {
        background-color: #102b46 !important;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: #ffffff !important;
    }

    .stApp input,
    .stApp textarea {
        color: #102b46 !important;
        background-color: #ffffff !important;
    }

    .main-title {
        background: linear-gradient(100deg, #102b46, #176b87);
        padding: 28px;
        border-radius: 12px;
        margin-bottom: 20px;
    }

    .main-title h1 {
        color: #ffffff !important;
        margin: 0;
    }

    .main-title p {
        color: #e4f0f5 !important;
        margin-top: 8px;
    }

    div[data-testid="stMetric"] {
        background: #ffffff !important;
        padding: 15px;
        border-radius: 10px;
        border-bottom: 3px solid #159b72;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #102b46 !important;
    }

    .machine-card {
        background: #ffffff;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    .machine-name {
        color: #102b46 !important;
        font-size: 20px;
        font-weight: bold;
    }

    .machine-product {
        color: #526779 !important;
        margin-top: 8px;
    }

    .machine-status {
        font-weight: bold;
        margin-top: 8px;
    }

    [data-testid="stExpander"] {
        background-color: #ffffff !important;
        border-radius: 10px;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary span {
        color: #102b46 !important;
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
# VALIDAÇÃO DOS DADOS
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
        "Colunas ausentes no arquivo CSV: "
        + ", ".join(missing_columns)
    )

    st.stop()


for column in [
    "parts_produced",
    "production_hours",
    "other_hours"
]:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0)


for column in [
    "machine",
    "status",
    "product"
]:

    df[column] = (
        df[column]
        .fillna("Não informado")
        .astype(str)
    )


# ==========================================
# IDENTIFICAÇÃO DAS MÁQUINAS
# ==========================================

def display_machine_name(machine_name):

    return str(machine_name).replace(
        "MACHINE",
        "MÁQUINA"
    )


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
    "Projeto independente de portfólio com dados fictícios. "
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


filtered_df = df[
    df["status"].isin(selected_status)
].copy()


if search:

    machine_search = filtered_df["machine"].apply(
        display_machine_name
    )

    filtered_df = filtered_df[
        filtered_df["machine"].str.contains(
            search,
            case=False,
            na=False
        )
        |
        machine_search.str.contains(
            search,
            case=False,
            na=False
        )
        |
        filtered_df["product"].str.contains(
            search,
            case=False,
            na=False
        )
    ]


if filtered_df.empty:

    st.warning(
        "Nenhuma máquina encontrada com os filtros selecionados."
    )

    st.stop()


# ==========================================
# INDICADORES GERAIS
# ==========================================

st.markdown(
    "<h2 style='color:#102b46 !important;'>Indicadores gerais</h2>",
    unsafe_allow_html=True
)


total_machines = len(filtered_df)

production_df = filtered_df[
    filtered_df["status"].apply(
        lambda status: "producao" in normalize_text(status)
    )
]

machines_producing = len(production_df)

total_parts = filtered_df["parts_produced"].sum()

production_hours = filtered_df["production_hours"].sum()

other_hours = filtered_df["other_hours"].sum()

machines_stopped = total_machines - machines_producing


col1, col2, col3 = st.columns(3)

col1.metric(
    "Máquinas exibidas",
    total_machines
)

col2.metric(
    "Máquinas em produção",
    machines_producing
)

col3.metric(
    "Máquinas fora de produção",
    machines_stopped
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
# ANÁLISE DA PRODUÇÃO
# ==========================================

st.markdown("---")

st.markdown(
    "<h2 style='color:#102b46 !important;'>Análise da produção</h2>",
    unsafe_allow_html=True
)


chart1, chart2 = st.columns(2)


with chart1:

    status_count = (
        filtered_df["status"]
        .value_counts()
        .reset_index()
    )

    status_count.columns = [
        "Status",
        "Quantidade"
    ]

    status_colors = {
        status: get_status_color(status)
        for status in status_count["Status"]
    }

    fig_status = px.pie(
        status_count,
        names="Status",
        values="Quantidade",
        hole=0.55,
        title="Distribuição das máquinas por status",
        color="Status",
        color_discrete_map=status_colors
    )

    fig_status.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(
            color="#102b46",
            size=13
        ),
        title=dict(
            font=dict(
                color="#102b46",
                size=18
            )
        ),
        legend=dict(
            font=dict(color="#102b46")
        ),
        margin=dict(
            t=65,
            b=20,
            l=20,
            r=20
        )
    )

    fig_status.update_traces(
        textfont=dict(
            color="#ffffff",
            size=13
        ),
        marker=dict(
            line=dict(
                color="#ffffff",
                width=2
            )
        )
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )


with chart2:

    production_chart = filtered_df.sort_values(
        "parts_produced",
        ascending=True
    ).copy()

    production_chart["machine_display"] = (
        production_chart["machine"].apply(
            display_machine_name
        )
    )

    fig_production = px.bar(
        production_chart,
        x="parts_produced",
        y="machine_display",
        orientation="h",
        title="Quantidade de peças por máquina",
        labels={
            "parts_produced": "Peças produzidas",
            "machine_display": "Máquina"
        },
        color_discrete_sequence=["#159b72"]
    )

    fig_production.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(
            color="#102b46",
            size=13
        ),
        title=dict(
            font=dict(
                color="#102b46",
                size=18
            )
        ),
        xaxis=dict(
            title_font=dict(color="#102b46"),
            tickfont=dict(color="#102b46"),
            gridcolor="#e5eaf0"
        ),
        yaxis=dict(
            title_font=dict(color="#102b46"),
            tickfont=dict(color="#102b46")
        ),
        margin=dict(
            t=65,
            b=35,
            l=20,
            r=20
        )
    )

    st.plotly_chart(
        fig_production,
        use_container_width=True
    )


# ==========================================
# ACOMPANHAMENTO INDIVIDUAL DAS MÁQUINAS
# ==========================================

st.markdown("---")

st.markdown(
    "<h2 style='color:#102b46 !important;'>Acompanhamento individual das máquinas</h2>",
    unsafe_allow_html=True
)


for _, machine in filtered_df.iterrows():

    # Dados individuais da linha atual
    machine_name = display_machine_name(
        machine["machine"]
    )

    product = str(machine["product"])

    status = str(machine["status"]).strip()

    operator = str(machine["last_operator"])

    last_update = str(machine["last_update"])

    # A cor é calculada individualmente para cada máquina
    status_color = get_status_color(status)

    # Proteção para exibição de texto no HTML
    safe_name = html.escape(machine_name)
    safe_product = html.escape(product)
    safe_status = html.escape(status)

    st.markdown(
        f"""
        <div class="machine-card"
             style="border-left: 6px solid {status_color};">

            <div class="machine-name">
                🏭 {safe_name}
            </div>

            <div class="machine-product">
                Produto: {safe_product}
            </div>

            <div class="machine-status"
                 style="color: {status_color} !important;">
                ● Status: {safe_status}
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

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
        operator
    )

    st.caption(
        f"Última atualização: {last_update}"
    )


# ==========================================
# TABELA DETALHADA
# ==========================================

st.markdown("---")

with st.expander("Consultar tabela completa de dados"):

    display_df = filtered_df.copy()

    display_df["machine"] = display_df["machine"].apply(
        display_machine_name
    )

    display_df = display_df.rename(
        columns={
            "machine": "Máquina",
            "status": "Status",
            "product": "Produto",
            "parts_produced": "Peças produzidas",
            "production_hours": "Horas em produção",
            "other_hours": "Horas em outros status",
            "last_operator": "Último operador",
            "last_update": "Última atualização"
        }
    )

    st.dataframe(
        display_df,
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
