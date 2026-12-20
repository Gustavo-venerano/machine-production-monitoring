from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Monitoramento de Produção",
    page_icon="🏭",
    layout="wide"
)
# GRÁFICOS
st.markdown("---")
st.subheader("Análise da produção")

chart1, chart2 = st.columns(2)

with chart1:
    status_count = filtered_df["status"].value_counts().reset_index()
    status_count.columns = ["Status", "Quantidade"]

    fig_status = px.pie(
        status_count,
        names="Status",
        values="Quantidade",
        hole=0.55,
        title="Distribuição das máquinas por status",
        color_discrete_sequence=["#159b72", "#176b87", "#f0a43c", "#64748b", "#9b59b6"]
    )

    fig_status.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(color="#102b46", size=13),
        title=dict(font=dict(color="#102b46", size=18)),
        legend=dict(font=dict(color="#102b46")),
        margin=dict(t=65, b=20, l=20, r=20)
    )

    fig_status.update_traces(
        textfont=dict(color="#ffffff", size=13),
        marker=dict(line=dict(color="#ffffff", width=2))
    )

    st.plotly_chart(fig_status, use_container_width=True)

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
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(color="#102b46", size=13),
        title=dict(font=dict(color="#102b46", size=18)),
        xaxis=dict(
            title_font=dict(color="#102b46"),
            tickfont=dict(color="#102b46"),
            gridcolor="#e5eaf0"
        ),
        yaxis=dict(
            title_font=dict(color="#102b46"),
            tickfont=dict(color="#102b46")
        ),
        margin=dict(t=65, b=35, l=20, r=20)
    )

    st.plotly_chart(fig_production, use_container_width=True)
