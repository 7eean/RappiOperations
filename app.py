from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from data_loader import load_data
from insights_engine import generate_insights, insights_to_markdown
from query_engine import answer_query


# --------------------------------------------------
# Config
# --------------------------------------------------
st.set_page_config(
    page_title="Rappi Operations",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        :root {
            --rappi-red: #ff5a52;
            --rappi-red-dark: #f04d46;
            --bg: #f6f7fb;
            --card: #ffffff;
            --text: #18212f;
            --muted: #6b7280;
            --border: #e7eaf0;
            --shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
            --radius-xl: 24px;
            --radius-lg: 20px;
            --radius-md: 16px;
        }

        html, body, [class*="css"] {
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        .stApp {
            background: var(--bg);
        }

        .block-container {
            max-width: 1420px;
            padding-top: 1.2rem;
            padding-bottom: 1.6rem;
        }

        section[data-testid="stSidebar"] {
            background: #f2f3f7;
            border-right: 1px solid #e4e7ec;
        }

        section[data-testid="stSidebar"] .block-container {
            padding-top: 1.2rem;
        }

        .brand-wrap {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 1.1rem;
        }

        .brand-logo {
            width: 40px;
            height: 40px;
            border-radius: 999px;
            background: var(--rappi-red);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 18px;
            font-weight: 800;
            box-shadow: var(--shadow);
            flex-shrink: 0;
        }

        .brand-title {
            font-size: 1.65rem;
            font-weight: 800;
            color: #101828;
            line-height: 1.05;
            margin: 0;
        }

        .brand-subtitle {
            color: var(--muted);
            font-size: 0.92rem;
            margin-top: 2px;
        }

        .sidebar-label {
            font-size: 0.8rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            color: #344054;
            text-transform: uppercase;
            margin-top: 8px;
            margin-bottom: 8px;
        }

        .hero {
            background: linear-gradient(135deg, #ff564e 0%, #ff6c5a 100%);
            border-radius: var(--radius-xl);
            padding: 28px 30px;
            color: white;
            box-shadow: 0 16px 34px rgba(255, 90, 82, 0.24);
            margin-bottom: 14px;
            margin-top:55px;
        }

        .hero-inner {
            display: flex;
            align-items: center;
            gap: 22px;
        }

        .hero-icon {
            width: 68px;
            height: 68px;
            background: rgba(255,255,255,0.94);
            border-radius: 18px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 32px;
            color: var(--rappi-red);
            flex-shrink: 0;
        }

        .hero h1 {
            margin: 0;
            color: white;
            font-size: 2.3rem;
            line-height: 1.02;
            font-weight: 800;
            letter-spacing: -0.03em;
        }

        .hero p {
            margin: 10px 0 0 0;
            color: rgba(255,255,255,0.97);
            font-size: 1.03rem;
            line-height: 1.45;
            max-width: 900px;
        }

        .helper-copy {
            color: var(--muted);
            margin: 2px 0 16px 0;
            font-size: 0.97rem;
        }

        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            box-shadow: var(--shadow);
            padding: 20px;
        }

        .welcome-card {
            background: linear-gradient(180deg, #ffffff 0%, #fbfbfd 100%);
            border: 1px solid var(--border);
            border-radius: 28px;
            box-shadow: var(--shadow);
            padding: 34px 30px;
            margin-top: 8px;
        }

        .welcome-title {
            font-size: 2rem;
            font-weight: 800;
            color: #111827;
            margin: 0 0 10px 0;
            letter-spacing: -0.02em;
        }

        .welcome-subtitle {
            color: var(--muted);
            font-size: 1.02rem;
            line-height: 1.6;
            max-width: 820px;
            margin-bottom: 22px;
        }

        .welcome-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
            margin-top: 18px;
        }

        .welcome-mini {
            background: #fff;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 18px;
        }

        .welcome-mini-title {
            font-size: 0.95rem;
            font-weight: 800;
            color: #111827;
            margin-bottom: 6px;
        }

        .welcome-mini-copy {
            font-size: 0.94rem;
            color: var(--muted);
            line-height: 1.5;
        }

        .kpi-card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 18px;
            box-shadow: var(--shadow);
            padding: 16px 18px;
            min-height: 92px;
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .kpi-icon {
            width: 48px;
            height: 48px;
            border-radius: 14px;
            background: #fff3f1;
            color: var(--rappi-red);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
        }

        .kpi-label {
            font-size: 0.78rem;
            font-weight: 800;
            color: var(--muted);
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 3px;
        }

        .kpi-value {
            font-size: 1.95rem;
            font-weight: 800;
            color: #111827;
            line-height: 1;
        }

        .section-title {
            font-size: 1.08rem;
            font-weight: 800;
            color: #111827;
            margin: 0;
        }

        .section-subtitle {
            color: var(--muted);
            font-size: 0.95rem;
            margin-top: 6px;
            margin-bottom: 14px;
        }

        .chat-shell {
            background: #fbfcfe;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 16px;
            margin-bottom: 12px;
        }

        .assistant-row {
            display: flex;
            align-items: flex-start;
            gap: 12px;
        }

        .assistant-badge {
            width: 38px;
            height: 38px;
            border-radius: 999px;
            background: #fff0ef;
            color: var(--rappi-red);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
            flex-shrink: 0;
            margin-top: 2px;
        }

        .assistant-copy {
            color: #1f2937;
            font-size: 1rem;
            line-height: 1.56;
        }

        .sug-title {
            color: var(--muted);
            font-size: 0.9rem;
            margin-top: 18px;
            margin-bottom: 8px;
        }

        .chip-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }

        .chip {
            display: inline-flex;
            align-items: center;
            padding: 8px 13px;
            border-radius: 999px;
            border: 1px solid #f4c7c3;
            background: #fff8f7;
            color: #374151;
            font-size: 0.92rem;
            font-weight: 500;
        }

        .note-box {
            background: #f7f8fb;
            border: 1px solid #eceff3;
            border-radius: 16px;
            padding: 15px 16px;
            color: var(--muted);
            font-size: 0.94rem;
            line-height: 1.5;
        }

        .insight-card {
            background: #fff;
            border: 1px solid var(--border);
            border-left: 6px solid var(--rappi-red);
            border-radius: 18px;
            box-shadow: var(--shadow);
            padding: 16px;
            margin-bottom: 12px;
        }

        .insight-title {
            font-size: 1rem;
            font-weight: 800;
            color: #111827;
            margin-bottom: 8px;
        }

        .insight-label {
            font-weight: 700;
            color: #111827;
        }

        .footer-mini {
            text-align: center;
            color: var(--muted);
            font-size: 0.9rem;
            margin-top: 18px;
            margin-bottom: 4px;
        }

        .stButton > button, .stDownloadButton > button {
            width: 100%;
            background: var(--rappi-red) !important;
            color: white !important;
            border: none !important;
            border-radius: 14px !important;
            font-weight: 700 !important;
            min-height: 48px;
        }

        .stButton > button:hover, .stDownloadButton > button:hover {
            background: var(--rappi-red-dark) !important;
            color: white !important;
        }

        div[data-testid="stChatInput"] {
            margin-top: 12px;
        }

        div[data-testid="stChatInput"] > div {
            border-radius: 16px !important;
        }

        div[data-testid="stChatMessage"] {
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
        }

        div[data-baseweb="select"] > div {
            border-radius: 14px !important;
            min-height: 46px;
        }

        section[data-testid="stFileUploader"] > div {
            background: #fff;
            border: 1px dashed #cfd4dc;
            border-radius: 16px;
            padding: 8px;
        }

        .stDataFrame {
            margin-top: 12px;
            margin-bottom: 2px;
        }

        ul {
            padding-left: 1.15rem;
        }

        hr {
            margin-top: 1rem !important;
            margin-bottom: 1rem !important;
        }

        @media (max-width: 900px) {
            .hero-inner {
                flex-direction: column;
                align-items: flex-start;
            }

            .welcome-grid {
                grid-template-columns: 1fr;
            }
        }

        .welcome-card {
    background: linear-gradient(180deg, #ffffff 0%, #fbfbfd 100%);
    border: 1px solid var(--border);
    border-radius: 28px;
    box-shadow: var(--shadow);
    padding: 34px 30px 24px 30px;
    margin-top: 38px;
    margin-bottom: 16px;
}

.welcome-title {
    font-size: 2rem;
    font-weight: 800;
    color: #111827;
    margin: 0 0 10px 0;
    letter-spacing: -0.02em;
}

.welcome-subtitle {
    color: var(--muted);
    font-size: 1.02rem;
    line-height: 1.6;
    max-width: 820px;
    margin-bottom: 0;
}

.welcome-mini {
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 18px;
    box-shadow: var(--shadow);
    min-height: 140px;
}

.welcome-mini-title {
    font-size: 0.95rem;
    font-weight: 800;
    color: #111827;
    margin-bottom: 8px;
}

.welcome-mini-copy {
    font-size: 0.94rem;
    color: var(--muted);
    line-height: 1.55;
}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------
def build_chart(table: pd.DataFrame | None, chart_spec: dict | None):
    if table is None or chart_spec is None or table.empty:
        return None

    fig, ax = plt.subplots(figsize=(7, 3.8))

    if chart_spec["type"] == "line":
        data = table.sort_values(chart_spec["x"], ascending=False)
        ax.plot(data[chart_spec["x"]], data[chart_spec["y"]], marker="o")
        ax.set_xlabel("Semana")
        ax.set_ylabel(chart_spec["y"])
        ax.set_title(chart_spec.get("title", "Tendencia"))
        ax.invert_xaxis()
        ax.grid(True, alpha=0.25)

    return fig


def build_dashboard_chart(option: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(7, 4))

    if option == "Top 10 Lead Penetration":
        df = metrics_df[
            (metrics_df["METRIC"] == "Lead Penetration")
            & (metrics_df["WEEK_NUM"] == 0)
        ]
        top = (
            df.groupby("ZONE", as_index=False)["VALUE"]
            .mean()
            .sort_values("VALUE", ascending=False)
            .head(10)
        )
        ax.barh(top["ZONE"], top["VALUE"])
        ax.set_title("Top 10 zonas por Lead Penetration")
        ax.invert_yaxis()

    elif option == "Perfect Orders por segmento":
        df = metrics_df[
            (metrics_df["METRIC"] == "Perfect Orders")
            & (metrics_df["WEEK_NUM"] == 0)
        ]
        comp = df.groupby("ZONE_TYPE", as_index=False)["VALUE"].mean()
        ax.bar(comp["ZONE_TYPE"], comp["VALUE"])
        ax.set_title("Perfect Orders por segmento")

    elif option == "Crecimiento Orders vs Lead Penetration":
        lead = metrics_df[
            (metrics_df["METRIC"] == "Lead Penetration")
            & (metrics_df["WEEK_NUM"] == 0)
        ]
        lead = (
            lead.groupby(["COUNTRY", "CITY", "ZONE"], as_index=False)["VALUE"]
            .mean()
            .rename(columns={"VALUE": "LEAD_PEN"})
        )

        orders_pivot = (
            orders_df.pivot_table(
                index=["COUNTRY", "CITY", "ZONE"],
                columns="WEEK_NUM",
                values="VALUE",
                aggfunc="sum",
            )
            .reset_index()
        )

        if 0 in orders_pivot.columns and 5 in orders_pivot.columns:
            merged = lead.merge(
                orders_pivot, on=["COUNTRY", "CITY", "ZONE"], how="inner"
            )
            merged = merged[merged[5] > 0].copy()
            merged["ORDER_GROWTH_5W"] = (merged[0] / merged[5]) - 1

            ax.scatter(merged["LEAD_PEN"], merged["ORDER_GROWTH_5W"])
            ax.set_xlabel("Lead Penetration")
            ax.set_ylabel("Crecimiento de Orders (5W)")
            ax.set_title("Crecimiento de Orders vs Lead Penetration")
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5, 0.5, "No hay semanas 0 y 5 disponibles", ha="center", va="center")
            ax.axis("off")

    return fig


@st.cache_data(show_spinner=False)
def cached_load_data(path_str: str):
    return load_data(path_str)


@st.cache_data(show_spinner=False)
def cached_generate_insights(metrics_df: pd.DataFrame, orders_df: pd.DataFrame):
    return generate_insights(metrics_df, orders_df)


def render_kpi(label: str, value: str, icon: str):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chips(items: list[str]):
    if not items:
        return
    chips_html = "".join([f'<span class="chip">{item}</span>' for item in items])
    st.markdown(f'<div class="chip-wrap">{chips_html}</div>', unsafe_allow_html=True)

def render_welcome():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-inner">
                <div class="hero-icon">📊</div>
                <div>
                    <h1>Rappi Operations</h1>
                    <p>Asistente de análisis operativo con consultas en lenguaje natural, visualizaciones e insights automáticos para usuarios no técnicos.</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="welcome-card">
            <div class="welcome-title">Bienvenido</div>
            <div class="welcome-subtitle">
                Esta demo permite explorar el dataset operativo del caso técnico con preguntas en lenguaje natural,
                visualizaciones rápidas e insights ejecutivos. Para empezar, subí el archivo Excel desde la barra lateral.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="welcome-mini">
                <div class="welcome-mini-title">💬 Consultas guiadas</div>
                <div class="welcome-mini-copy">
                    Hacé preguntas sobre rankings, comparaciones, tendencias, promedios y cruces entre métricas.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="welcome-mini">
                <div class="welcome-mini-title">📈 Visualizaciones</div>
                <div class="welcome-mini-copy">
                    Explorá gráficos rápidos para detectar patrones de performance y oportunidades operativas.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            """
            <div class="welcome-mini">
                <div class="welcome-mini-title">🧠 Insights automáticos</div>
                <div class="welcome-mini-copy">
                    Generá hallazgos con impacto y recomendación para equipos de Strategy, Planning & Analytics y Operations.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-wrap">
            <div class="brand-logo">◓</div>
            <div>
                <div class="brand-title">Rappi Operations</div>
                <div class="brand-subtitle">AI Assistant</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-label">Configuración</div>', unsafe_allow_html=True)
    st.caption("Cargá el archivo fuente y usá el panel como demo interactiva.")

    file = st.file_uploader("Subí el Excel del caso", type=["xlsx"], label_visibility="visible")

    st.markdown("---")
    st.markdown('<div class="sidebar-label">Preguntas sugeridas</div>', unsafe_allow_html=True)
    st.markdown(
        """
- Top 5 zonas con mayor Lead Penetration esta semana  
- Compara Perfect Orders entre Wealthy y Non Wealthy en México  
- Promedio de Lead Penetration por país  
- Qué zonas tienen alto Lead Penetration pero bajo Perfect Orders  
- Qué países tiene este excel  
        """
    )

    st.markdown("---")
    st.markdown(
        """
        <div class="card" style="background:#f8f8fb; padding:16px;">
            <div style="font-weight:800; font-size:0.9rem; margin-bottom:8px;">💡 Tip para la demo</div>
            <div style="color:#6b7280; font-size:0.95rem; line-height:1.5;">
                Empezá con una consulta simple, seguí con una comparación y cerrá con insights automáticos.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Welcome state
# --------------------------------------------------
if file is None:
    render_welcome()
    st.stop()


# --------------------------------------------------
# File handling
# --------------------------------------------------
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
local_path = data_dir / "rappi_case.xlsx"
local_path.write_bytes(file.getbuffer())

try:
    with st.spinner("Cargando y transformando el Excel..."):
        metrics_df, orders_df, _ = cached_load_data(str(local_path.resolve()))
except Exception as e:
    st.error(f"Error cargando el archivo: {e}")
    st.stop()


# --------------------------------------------------
# Header
# --------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-inner">
            <div class="hero-icon">📊</div>
            <div>
                <h1>Rappi Operations</h1>
                <p>Asistente de análisis operativo con consultas en lenguaje natural, visualizaciones e insights automáticos para usuarios no técnicos.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="helper-copy">Solución gratuita basada en lógica determinística, pandas e insights automáticos.</div>',
    unsafe_allow_html=True,
)


# --------------------------------------------------
# KPIs
# --------------------------------------------------
countries = metrics_df["COUNTRY"].nunique()
cities = metrics_df["CITY"].nunique()
zones = metrics_df["ZONE"].nunique()
metrics_count = metrics_df["METRIC"].nunique()

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi("Países", str(countries), "🌐")
with k2:
    render_kpi("Ciudades", str(cities), "🏙️")
with k3:
    render_kpi("Zonas", str(zones), "📍")
with k4:
    render_kpi("Métricas", str(metrics_count), "📈")

st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)


# --------------------------------------------------
# Layout main
# --------------------------------------------------
left, right = st.columns([1.08, 0.92], gap="large")

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Chat de análisis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Hacé preguntas en lenguaje natural sobre performance, comparaciones, tendencias y oportunidades.</div>',
        unsafe_allow_html=True,
    )

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hola. Puedo ayudarte a explorar el dataset operativo con rankings, comparaciones, "
                    "tendencias temporales, cruces entre métricas y preguntas sobre el contenido del archivo."
                ),
                "suggestions": [
                    "Top 5 zonas con mayor Lead Penetration esta semana",
                    "Compara Perfect Orders entre Wealthy y Non Wealthy en México",
                    "Qué países tiene este excel",
                ],
            }
        ]

    for msg in st.session_state.messages:
        if msg["role"] == "assistant":
            st.markdown('<div class="chat-shell">', unsafe_allow_html=True)
            st.markdown(
                f"""
                <div class="assistant-row">
                    <div class="assistant-badge">🤖</div>
                    <div class="assistant-copy">{msg["content"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if msg.get("table") is not None:
                st.dataframe(msg["table"], use_container_width=True, hide_index=True)

            if msg.get("chart") is not None:
                fig = build_chart(msg["table"], msg["chart"])
                if fig:
                    st.pyplot(fig, clear_figure=True)

            if msg.get("suggestions"):
                st.markdown('<div class="sug-title">Sugerencias</div>', unsafe_allow_html=True)
                render_chips(msg["suggestions"])

            st.markdown("</div>", unsafe_allow_html=True)

        else:
            with st.chat_message("user"):
                st.write(msg["content"])

    prompt = st.chat_input("Escribí una pregunta sobre operaciones")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.spinner("Analizando consulta..."):
            result = answer_query(prompt, metrics_df, orders_df)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result.answer,
                "table": result.table,
                "chart": result.chart_spec,
                "suggestions": result.suggestions or [],
            }
        )
        st.rerun()

    st.markdown(
        """
        <div style="margin-top:12px; color:#98a2b3; font-size:0.9rem;">
            Ejemplos: rankings, comparaciones, tendencias, promedios, cruces entre métricas y exploración del dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Insights automáticos</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Detecta hallazgos relevantes para Strategy, Planning & Analytics y Operations.</div>',
        unsafe_allow_html=True,
    )

    run_insights = st.button("Generar insights ejecutivos", use_container_width=True)

    if run_insights:
        with st.spinner("Generando insights automáticos..."):
            insights = cached_generate_insights(metrics_df, orders_df)
            md = insights_to_markdown(insights)

        if not insights:
            st.warning("No se detectaron insights relevantes con los umbrales actuales.")
        else:
            st.session_state["latest_insights_md"] = md
            st.session_state["latest_insights"] = insights

    latest_insights = st.session_state.get("latest_insights", [])

    if latest_insights:
        for idx, insight in enumerate(latest_insights[:5], 1):
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-title">{idx}. {insight.title}</div>
                    <div><span class="insight-label">Hallazgo:</span> {insight.finding}</div>
                    <div style="margin-top:8px;"><span class="insight-label">Impacto:</span> {insight.impact}</div>
                    <div style="margin-top:8px;"><span class="insight-label">Recomendación:</span> {insight.recommendation}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.download_button(
            "Descargar reporte ejecutivo (.md)",
            data=st.session_state["latest_insights_md"].encode("utf-8"),
            file_name="executive_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    else:
        st.markdown(
            """
            <div class="note-box">
                Generá el análisis para ver los principales hallazgos del dataset y descargar el reporte ejecutivo en formato Markdown.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Visualizaciones rápidas</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Exploración rápida de patrones clave del dataset.</div>',
        unsafe_allow_html=True,
    )

    chart_option = st.selectbox(
        "Elegí una visualización",
        [
            "Top 10 Lead Penetration",
            "Perfect Orders por segmento",
            "Crecimiento Orders vs Lead Penetration",
        ],
    )

    fig = build_dashboard_chart(chart_option, metrics_df, orders_df)
    if fig:
        st.pyplot(fig, clear_figure=True)

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="footer-mini">
        <strong>Rappi Operations AI Assistant</strong> &nbsp; • &nbsp; 100% gratuito &nbsp; • &nbsp; Python + pandas + Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)