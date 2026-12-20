from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Machine Production Monitoring", page_icon="🏭", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "machines.csv"

STATUS_COLORS = {
    "PRODUÇÃO": "#16a085",
    "SETUP / PREPARAÇÃO": "#f1c40f",
    "MANUTENÇÃO": "#e74c3c",
    "AGUARDANDO": "#e67e22",
    "RETRABALHO": "#8e44ad",
    "SEM PLANEJAMENTO": "#3498db",
}

@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)

df = load_data()
st.title("🏭 Painel de Produção")
st.caption("Demonstração educacional com dados fictícios. Não representa dados ou sistemas internos de nenhuma empresa.")

with st.sidebar:
    st.header("Filtros")
    all_statuses = sorted(df["status"].unique())
    selected_status = st.multiselect("Status da máquina", all_statuses, default=all_statuses)
    search = st.text_input("Buscar máquina ou produto")
    st.divider()
    st.caption("Fonte demonstrativa: data/machines.csv")

filtered = df[df["status"].isin(selected_status)].copy()
if search:
    mask = (
        filtered["machine"].str.contains(search, case=False, na=False)
        | filtered["product"].str.contains(search, case=False, na=False)
    )
    filtered = filtered[mask]

total = len(filtered)
producing = int((filtered["status"] == "PRODUÇÃO").sum())
production_hours = float(filtered["production_hours"].sum())
stopped_hours = float(filtered["other_hours"].sum())
parts = int(filtered["parts_produced"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Máquinas exibidas", f"{total}")
c2.metric("Em produção", f"{producing}", f"{(producing / total * 100):.1f}% do total" if total else "0%")
c3.metric("Peças produzidas", f"{parts:,}".replace(",", "."))
c4.metric("Horas em produção", f"{production_hours:,.1f} h".replace(",", "X").replace(".", ",").replace("X", "."))

st.divider()
left, right = st.columns([1.15, 1])
with left:
    st.subheader("Distribuição por status")
    if not filtered.empty:
        status_counts = filtered["status"].value_counts().rename_axis("Status").reset_index(name="Máquinas")
        fig = px.pie(status_counts, names="Status", values="Máquinas", hole=0.55,
                     color="Status", color_discrete_map=STATUS_COLORS)
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhuma máquina corresponde aos filtros.")
with right:
    st.subheader("Peças produzidas por máquina")
    if not filtered.empty:
        fig = px.bar(filtered.sort_values("parts_produced", ascending=True),
                     x="parts_produced", y="machine", orientation="h",
                     labels={"parts_produced": "Peças", "machine": "Máquina"})
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Monitoramento individual")
if filtered.empty:
    st.info("Nenhuma máquina encontrada.")
else:
    cols = st.columns(3)
    for idx, (_, row) in enumerate(filtered.iterrows()):
        color = STATUS_COLORS.get(row["status"], "#64748b")
        with cols[idx % 3]:
            st.markdown(
                f"""<div style="border:1px solid #d6dbe1;border-left:6px solid {color};
                border-radius:10px;padding:14px;margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;gap:8px;">
                <b>{row['machine']}</b><span style="font-size:12px;background:{color};
                color:#10202a;padding:4px 8px;border-radius:12px;">{row['status']}</span></div>
                <p style="margin:12px 0 4px;color:#64748b;font-size:12px;">PRODUTO EM FABRICAÇÃO</p>
                <b>{row['product']}</b>
                <hr style="border:0;border-top:1px solid #e5e7eb;margin:10px 0;">
                <div style="font-size:13px;line-height:1.8;">
                Peças produzidas: <b>{int(row['parts_produced'])}</b><br>
                Tempo de produção: <b>{row['production_hours']:.1f} h</b><br>
                Outros status: <b>{row['other_hours']:.1f} h</b><br>
                Último apontamento: <b>{row['last_operator']}</b><br>
                Data/hora: <b>{row['last_update']}</b>
                </div></div>""",
                unsafe_allow_html=True,
            )

with st.expander("Ver dados em tabela"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)

st.caption("Portfólio de demonstração • Python + Pandas + Streamlit + Plotly")
