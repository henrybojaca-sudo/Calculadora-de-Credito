"""
Calculadora de Crédito e Inversión
Matemática Financiera — Streamlit App
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.financial import (
    # Tasas
    tasa_nominal_a_efectiva, tasa_efectiva_a_nominal, tasa_equivalente,
    # Interés Simple
    interes_simple_monto_final, interes_simple_interes,
    interes_simple_capital, interes_simple_tasa, interes_simple_tiempo,
    tabla_interes_simple,
    # Interés Compuesto
    interes_compuesto_monto_final, interes_compuesto_valor_presente,
    interes_compuesto_tasa, interes_compuesto_tiempo,
    tabla_interes_compuesto,
    # Anualidades
    anualidad_cuota_ordinaria, anualidad_vp_ordinaria, anualidad_vf_ordinaria,
    anualidad_cuota_anticipada, anualidad_vp_anticipada, anualidad_vf_anticipada,
    anualidad_cuota_desde_vf,
    # Gradientes
    gradiente_aritmetico_vp, gradiente_aritmetico_vf,
    gradiente_geometrico_vp, gradiente_geometrico_vf,
    tabla_gradiente,
    # Amortización
    amortizacion_frances, amortizacion_aleman, amortizacion_americano,
    # VPN / TIR
    calcular_vpn, calcular_tires, tabla_vpn_sensibilidad,
    # Plan de Ahorro
    plan_ahorro_tabla, plan_ahorro_vf,
    plan_ahorro_cuota_para_meta, plan_ahorro_meses_para_meta,
    # Formato
    fmt_currency, fmt_number, fmt_percent,
)
from utils.ui import (
    metric_card, result_box, mostrar_tabla, money_input, rate_input, descargar_excel,
)

# ─────────────────────────────────────────────
# CONFIGURACIÓN GENERAL
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Calculadora Financiera",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS personalizado
st.markdown("""
<style>
    /* ── Espaciado global compacto ── */
    .block-container {
        padding-top: 3.2rem !important;  /* deja visible el título bajo la barra de Streamlit */
        padding-bottom: 0.5rem !important;
        max-width: 100% !important;
    }
    /* Títulos más pequeños */
    h1 { font-size: 1.25rem !important; margin-bottom: 0.3rem !important; }
    h2 { font-size: 1.05rem !important; margin-bottom: 0.2rem !important; }
    h3 { font-size: 0.95rem !important; margin-bottom: 0.15rem !important; }
    /* Reducir espacio entre widgets */
    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stVerticalBlock"] > div { gap: 0.2rem !important; }
    div[data-testid="stHorizontalBlock"] { gap: 0.5rem !important; }
    /* Inputs más compactos */
    [data-testid="stNumberInput"], [data-testid="stSelectbox"],
    [data-testid="stRadio"], [data-testid="stTextInput"] {
        margin-bottom: 0 !important;
    }
    /* Métricas nativas compactas */
    [data-testid="stMetric"] { padding: 0.2rem 0 !important; }
    [data-testid="stMetricLabel"] { font-size: 0.72rem !important; }
    [data-testid="stMetricValue"] { font-size: 1.1rem !important; }
    /* Caption compacto */
    [data-testid="stCaptionContainer"] { margin-top: -0.4rem !important; font-size: 0.72rem !important; }
    /* Sidebar compacta */
    [data-testid="stSidebar"] { min-width: 200px !important; max-width: 220px !important; }
    [data-testid="stSidebar"] h2 { font-size: 0.95rem !important; }
    /* Tabs sin margen extra */
    .stTabs [data-baseweb="tab-list"] { gap: 6px; margin-bottom: 0; }
    .stTabs [data-baseweb="tab"] { border-radius: 6px 6px 0 0; padding: 4px 12px; font-size: 0.82rem; }
    /* Divider compacto */
    hr { margin: 0.3rem 0 !important; }
    /* Reducir padding de expanders */
    .streamlit-expanderContent { padding: 0.4rem !important; }
    /* Alertas compactas */
    [data-testid="stAlert"] { padding: 0.4rem 0.8rem !important; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 0.6rem 1rem;
        border-radius: 8px;
        color: white;
        margin-bottom: 0.3rem;
    }
    .metric-card h3 { margin: 0; font-size: 0.78rem; opacity: 0.85; }
    .metric-card h2 { margin: 0.1rem 0 0; font-size: 1.25rem; font-weight: 700; }
    .result-box {
        background: #f0f4ff;
        color: #1e1b4b;
        border-left: 4px solid #4f46e5;
        padding: 0.4rem 0.8rem;
        border-radius: 0 6px 6px 0;
        margin: 0.25rem 0;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


PERIODOS_NOMBRES = {
    "Anual": 1,
    "Semestral": 2,
    "Trimestral": 4,
    "Bimestral": 6,
    "Mensual": 12,
    "Quincenal": 24,
    "Semanal": 52,
    "Diario": 365,
}

# ─────────────────────────────────────────────
# MÓDULO 0: PLAN DE AHORRO
# ─────────────────────────────────────────────

def modulo_plan_ahorro(moneda: str):
    st.markdown("### 💰 Plan de Ahorro — Simulador de Inversión Periódica")

    # ── Fila 1: tasas (todo en una línea) ─────────────────────────────
    m_map = {"Mensual": 12, "Bimestral": 6, "Trimestral": 4, "Semestral": 2, "Anual": 1}
    c1, c2, c3, c4, c5, c6 = st.columns([1.4, 1, 1.2, 1, 1, 1])
    metodo = c1.selectbox("Método", ["Tasa Periódica", "Tasa Nominal Anual", "Tasa Efectiva Anual"], label_visibility="visible")
    per_pago = c3.selectbox("Período de pago", list(m_map.keys()), index=0)
    m = m_map[per_pago]

    if metodo == "Tasa Periódica":
        tasa_periodica = rate_input("Tasa Periódica (%)", 1.0, contenedor=c2, min_value=0.001, step=0.01)
    elif metodo == "Tasa Nominal Anual":
        tasa_periodica = rate_input("Tasa Nominal (%)", 12.0, contenedor=c2, min_value=0.001) / m
    else:
        tea = rate_input("TEA (%)", 12.68, contenedor=c2, min_value=0.001)
        tasa_periodica = tasa_equivalente(tea, 1, m)
    tasa_nominal = tasa_periodica * m
    tasa_efectiva_anual = tasa_nominal_a_efectiva(tasa_nominal, m)

    c4.metric("T. Periódica", fmt_percent(tasa_periodica))
    c4.metric("T. Nominal", fmt_percent(tasa_nominal))
    c5.metric("TEA", fmt_percent(tasa_efectiva_anual))
    c5.metric("Períodos/año", m)

    st.divider()

    # ── Fila 2: parámetros del plan ───────────────────────────────────
    p1, p2, p3, p4, p5 = st.columns([1.5, 1.5, 1, 1, 1])
    with p1:
        ahorro_inicial = st.number_input("Ahorro Inicial", min_value=0.0, value=0.0, step=100_000.0,
                                         help="Saldo inicial antes de empezar a ahorrar")
        st.caption(fmt_currency(ahorro_inicial, moneda))
    with p2:
        cuota_ahorro = st.number_input("Cuota periódica", min_value=0.0, value=100_000.0, step=10_000.0,
                                       help="Monto que depositas al final de cada período")
        st.caption(fmt_currency(cuota_ahorro, moneda))
    with p3:
        plazo_anios = st.number_input("Plazo (años)", min_value=1, max_value=100, value=18, step=1)
    plazo_meses = plazo_anios * m
    p4.metric("Total períodos", plazo_meses)
    p5.metric("Plazo en meses", plazo_anios * 12)

    # ── Pestañas ──────────────────────────────────────────────────────
    tab_res, tab_tabla, tab_graf, tab_meta = st.tabs(
        ["Resultados", "Tabla de Ahorro", "Gráfica", "Calculadora de Metas"]
    )

    # Generar tabla
    df_ahorro = plan_ahorro_tabla(ahorro_inicial, cuota_ahorro, tasa_periodica, plazo_meses)
    vf_final = df_ahorro.iloc[-1]["Valor Final"]
    total_aportado = ahorro_inicial + cuota_ahorro * plazo_meses
    total_intereses = vf_final - total_aportado

    with tab_res:
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_card("Valor Final Acumulado", fmt_currency(vf_final, moneda))
        with c2:
            metric_card("Total Aportado", fmt_currency(total_aportado, moneda))
        with c3:
            metric_card("Total Intereses Ganados", fmt_currency(total_intereses, moneda))

        st.markdown("")
        col_r1, col_r2, col_r3 = st.columns(3)
        col_r1.metric(
            "Tasa efectiva anual",
            fmt_percent(tasa_efectiva_anual),
            help="Tasa efectiva anual equivalente a la tasa periódica aplicada"
        )
        col_r2.metric("Tasa periódica aplicada", fmt_percent(tasa_periodica))
        col_r3.metric("Plazo total", f"{plazo_anios} años / {plazo_meses} períodos")

        # Mini tabla anual
        st.markdown("#### Resumen Anual")
        cierres = df_ahorro.iloc[m::m]
        df_anual = pd.DataFrame({
            "Año": range(1, plazo_anios + 1),
            "Período": cierres["Período"].to_numpy(),
            "Valor Acumulado": cierres["Valor Final"].to_numpy(),
            "Intereses Acumulados": df_ahorro["Intereses"].cumsum().iloc[m::m].to_numpy(),
            "Total Aportado": ahorro_inicial + cuota_ahorro * cierres["Período"].to_numpy(),
        })
        mostrar_tabla(df_anual, moneda)

    with tab_tabla:
        st.markdown(f"**Tabla completa — {plazo_meses} períodos**")
        # Mostrar con paginación para tablas largas
        if plazo_meses > 100:
            mostrar_todos = st.checkbox("Mostrar todos los períodos", value=False)
            if mostrar_todos:
                mostrar_tabla(df_ahorro, moneda)
            else:
                periodos_muestra = st.slider("Rango de períodos a mostrar", 0, plazo_meses, (0, min(24, plazo_meses)))
                df_slice = df_ahorro[
                    (df_ahorro["Período"] >= periodos_muestra[0]) &
                    (df_ahorro["Período"] <= periodos_muestra[1])
                ]
                mostrar_tabla(df_slice, moneda)
        else:
            mostrar_tabla(df_ahorro, moneda)

        descargar_excel(df_ahorro, "plan_ahorro.xlsx")

    with tab_graf:
        col_g1, col_g2 = st.columns(2)

        with col_g1:
            # Evolución del valor acumulado
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(
                x=df_ahorro["Período"], y=df_ahorro["Valor Final"],
                name="Valor Acumulado", fill="tozeroy",
                line=dict(color="#4f46e5"), fillcolor="rgba(79,70,229,0.15)"
            ))
            # Línea de aportes sin interés
            aportes_sin_int = [ahorro_inicial + cuota_ahorro * t for t in range(plazo_meses + 1)]
            fig1.add_trace(go.Scatter(
                x=list(range(plazo_meses + 1)), y=aportes_sin_int,
                name="Solo aportes (sin interés)", line=dict(color="#f59e0b", dash="dash")
            ))
            fig1.update_layout(
                title="Crecimiento del Ahorro",
                xaxis_title="Período",
                yaxis_title="Valor",
                legend=dict(orientation="h", y=-0.2),
            )
            st.plotly_chart(fig1)

        with col_g2:
            # Composición final: aportes vs intereses
            fig2 = go.Figure(go.Pie(
                labels=["Aportes", "Intereses Ganados"],
                values=[max(total_aportado, 0), max(total_intereses, 0)],
                hole=0.4,
                marker_colors=["#4f46e5", "#22c55e"],
            ))
            fig2.update_layout(title="Composición del Valor Final")
            st.plotly_chart(fig2)

        # Intereses por período
        fig3 = px.bar(
            df_ahorro[df_ahorro["Período"] > 0],
            x="Período", y="Intereses",
            title="Intereses Generados por Período",
            color_discrete_sequence=["#22c55e"],
        )
        st.plotly_chart(fig3)

    with tab_meta:
        st.subheader("¿Cuánto necesito ahorrar para llegar a mi meta?")
        tipo_meta = st.radio(
            "Calcular",
            ["Cuota necesaria para una meta", "Tiempo para alcanzar una meta"],
            horizontal=True,
        )

        if tipo_meta == "Cuota necesaria para una meta":
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                meta_val = money_input(
                    "Meta de ahorro", moneda, min_value=1.0, value=100_000_000.0, step=1_000_000.0
                )
            meta_plazo = col_m2.number_input(
                "En cuántos períodos", min_value=1, max_value=36_500, value=plazo_meses, step=1
            )
            with col_m2:
                meta_inicial = money_input(
                    "Ahorro inicial", moneda, min_value=0.0, value=ahorro_inicial, step=100_000.0, key="meta_ini"
                )
            cuota_necesaria = plan_ahorro_cuota_para_meta(meta_val, meta_inicial, tasa_periodica, meta_plazo)
            metric_card("Cuota periódica necesaria", fmt_currency(cuota_necesaria, moneda))
            aportes = cuota_necesaria * meta_plazo + meta_inicial
            valor_final = plan_ahorro_vf(meta_inicial, cuota_necesaria, tasa_periodica, meta_plazo)
            if cuota_necesaria == 0:
                st.success("Tu ahorro inicial alcanza la meta sin aportes adicionales.")
            result_box("Total a aportar", fmt_currency(aportes, moneda))
            result_box("Intereses que generará", fmt_currency(valor_final - aportes, moneda))

        else:
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                meta_val2 = money_input(
                    "Meta de ahorro", moneda, min_value=1.0, value=100_000_000.0, step=1_000_000.0, key="meta_val2"
                )
            with col_m2:
                cuota_meta = money_input(
                    "Cuota periódica que puedes aportar",
                    moneda, min_value=0.0, value=cuota_ahorro, step=10_000.0, key="cuota_meta"
                )
                meta_inicial2 = money_input(
                    "Ahorro inicial", moneda, min_value=0.0, value=ahorro_inicial, step=100_000.0, key="meta_ini2"
                )
            periodos_necesarios = plan_ahorro_meses_para_meta(meta_val2, meta_inicial2, cuota_meta, tasa_periodica)
            if periodos_necesarios == 0:
                st.success("Tu ahorro inicial ya cubre la meta.")
            elif periodos_necesarios is not None:
                anios_nec = periodos_necesarios // m
                per_nec = periodos_necesarios % m
                metric_card("Períodos necesarios", f"{periodos_necesarios}")
                result_box("Equivale a", f"{anios_nec} año(s) y {per_nec} período(s)")
                result_box("Total aportado al llegar a la meta",
                           fmt_currency(meta_inicial2 + cuota_meta * periodos_necesarios, moneda))
            else:
                st.error("No es posible alcanzar esa meta con la cuota indicada en un plazo razonable.")


# ─────────────────────────────────────────────
# MÓDULO 1: CONVERSIÓN DE TASAS
# ─────────────────────────────────────────────

def modulo_conversion_tasas(moneda: str):
    st.markdown("### 🔄 Conversión de Tasas de Interés")
    tab1, tab2, tab3 = st.tabs(
        ["Nominal ↔ Efectiva", "Tasa Equivalente", "Tabla Comparativa"]
    )

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Nominal → Efectiva")
            tasa_nom = rate_input("Tasa Nominal Anual (%)", 12.0, key="nom1")
            cap_nom = st.selectbox("Capitalización", list(PERIODOS_NOMBRES.keys()), index=4, key="cap1")
            m_nom = PERIODOS_NOMBRES[cap_nom]
            tef = tasa_nominal_a_efectiva(tasa_nom, m_nom)
            metric_card("Tasa Efectiva Anual", fmt_percent(tef))
            result_box("Tasa periódica", fmt_percent(tasa_nom/m_nom))

        with col2:
            st.markdown("#### Efectiva → Nominal")
            tasa_ef = rate_input("Tasa Efectiva Anual (%)", 12.68, key="ef1")
            cap_ef = st.selectbox("Capitalización destino", list(PERIODOS_NOMBRES.keys()), index=4, key="cap2")
            m_ef = PERIODOS_NOMBRES[cap_ef]
            tnom_result = tasa_efectiva_a_nominal(tasa_ef, m_ef)
            metric_card("Tasa Nominal Anual", fmt_percent(tnom_result))
            result_box("Tasa periódica nominal", fmt_percent(tnom_result/m_ef))

    with tab2:
        st.subheader("Tasa Equivalente entre Períodos")
        col1, col2, col3 = st.columns(3)
        with col1:
            tasa_base = rate_input("Tasa conocida (%)", 12.0)
        with col2:
            per_origen = st.selectbox("Período de la tasa conocida", list(PERIODOS_NOMBRES.keys()), index=0)
        with col3:
            per_destino = st.selectbox("Período destino", list(PERIODOS_NOMBRES.keys()), index=4)

        n_origen = PERIODOS_NOMBRES[per_origen]
        n_destino = PERIODOS_NOMBRES[per_destino]
        tasa_equiv = tasa_equivalente(tasa_base, n_origen, n_destino)
        st.markdown("")
        metric_card(f"Tasa equivalente {per_destino.lower()}", fmt_percent(tasa_equiv, 6))
        result_box("Tasa efectiva anual de ambas", fmt_percent(tasa_equivalente(tasa_equiv, n_destino, 1)))

    with tab3:
        tasa_anual_comp = rate_input("Tasa Efectiva Anual (%)", 20.0, min_value=0.01, step=0.5)
        rows = []
        for nombre, m in PERIODOS_NOMBRES.items():
            te = tasa_equivalente(tasa_anual_comp, 1, m)  # de anual a subperíodo
            tn = tasa_efectiva_a_nominal(tasa_anual_comp, m)
            rows.append({
                "Período": nombre,
                "Períodos/año": m,
                "Tasa Efectiva Periódica (%)": fmt_percent(te, 6),
                "Tasa Nominal Anual (%)": fmt_percent(tn),
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True)


# ─────────────────────────────────────────────
# MÓDULO 2: INTERÉS SIMPLE
# ─────────────────────────────────────────────

def modulo_interes_simple(moneda: str):
    st.markdown("### 📈 Interés Simple")
    tab1, tab2 = st.tabs(["Calculadora", "Tabla de Capitalización"])

    with tab1:
        incognita = st.selectbox(
            "Variable a calcular",
            ["Monto Final (VF)", "Capital Inicial (VP)", "Tasa de Interés (i)", "Tiempo (t)"],
        )
        col1, col2 = st.columns(2)

        if incognita == "Monto Final (VF)":
            with col1:
                c = money_input("Capital Inicial (VP)", moneda, min_value=0.0, value=10_000.0, step=100.0)
                i = rate_input("Tasa de interés por período (%)", 2.0)
                t = st.number_input("Tiempo (períodos)", min_value=0.0, value=12.0, step=1.0)
            with col2:
                vf = interes_simple_monto_final(c, i, t)
                interes = interes_simple_interes(c, i, t)
                metric_card("Monto Final (VF)", fmt_currency(vf, moneda))
                result_box("Interés total generado", fmt_currency(interes, moneda))
                result_box("Capital inicial", fmt_currency(c, moneda))

        elif incognita == "Capital Inicial (VP)":
            with col1:
                vf = money_input("Monto Final (VF)", moneda, min_value=0.0, value=12_400.0, step=100.0)
                i = rate_input("Tasa de interés por período (%)", 2.0)
                t = st.number_input("Tiempo (períodos)", min_value=0.0, value=12.0, step=1.0)
            with col2:
                c = interes_simple_capital(vf, i, t)
                metric_card("Capital Inicial (VP)", fmt_currency(c, moneda))
                result_box("Interés total", fmt_currency(vf - c, moneda))

        elif incognita == "Tasa de Interés (i)":
            with col1:
                c = money_input("Capital Inicial (VP)", moneda, min_value=0.01, value=10_000.0, step=100.0)
                vf = money_input("Monto Final (VF)", moneda, min_value=0.01, value=12_400.0, step=100.0)
                t = st.number_input("Tiempo (períodos)", min_value=0.01, value=12.0, step=1.0)
            with col2:
                if vf < c:
                    st.warning("El monto final es menor que el capital: el resultado es negativo.")
                i = interes_simple_tasa(c, vf, t)
                metric_card("Tasa por período", fmt_percent(i))
                result_box("Tasa anual, si el período es mensual (×12)", fmt_percent(i * 12))

        else:  # Tiempo
            with col1:
                c = money_input("Capital Inicial (VP)", moneda, min_value=0.01, value=10_000.0, step=100.0)
                vf = money_input("Monto Final (VF)", moneda, min_value=0.01, value=12_400.0, step=100.0)
                i = rate_input("Tasa de interés por período (%)", 2.0, min_value=0.0001)
            with col2:
                if vf < c:
                    st.warning("El monto final es menor que el capital: el resultado es negativo.")
                t = interes_simple_tiempo(c, vf, i)
                metric_card("Tiempo (períodos)", fmt_number(t, 4))

    with tab2:
        st.subheader("Tabla de Capitalización Simple")
        col1, col2, col3 = st.columns(3)
        with col1:
            c_t = money_input("Capital (VP)", moneda, min_value=0.0, value=10_000.0, step=100.0, key="is_c")
        i_t = rate_input("Tasa por período (%)", 2.0, contenedor=col2, key="is_i")
        n_t = col3.number_input("Número de períodos", min_value=1, max_value=1_200, value=12, step=1, key="is_n")

        df = tabla_interes_simple(c_t, i_t, n_t)
        mostrar_tabla(df, moneda)

        fig = px.line(df, x="Período", y="Saldo Final", title="Crecimiento del Capital (Interés Simple)",
                      markers=True, color_discrete_sequence=["#4f46e5"])
        fig.update_layout(yaxis_title="Saldo Final", xaxis_title="Período")
        st.plotly_chart(fig)


# ─────────────────────────────────────────────
# MÓDULO 3: INTERÉS COMPUESTO
# ─────────────────────────────────────────────

def modulo_interes_compuesto(moneda: str):
    st.markdown("### 📊 Interés Compuesto")
    tab1, tab2 = st.tabs(["Calculadora", "Tabla y Gráfica"])

    with tab1:
        incognita = st.selectbox(
            "Variable a calcular",
            ["Valor Futuro (VF)", "Valor Presente (VP)", "Tasa de Interés (i)", "Tiempo (n)"],
        )
        col1, col2 = st.columns(2)

        if incognita == "Valor Futuro (VF)":
            with col1:
                vp = money_input("Valor Presente (VP)", moneda, min_value=0.0, value=10_000.0, step=100.0)
                i = rate_input("Tasa efectiva por período (%)", 2.0)
                n = st.number_input("Número de períodos (n)", min_value=0.0, value=12.0, step=1.0)
            with col2:
                vf = interes_compuesto_monto_final(vp, i, n)
                metric_card("Valor Futuro (VF)", fmt_currency(vf, moneda))
                result_box("Interés total generado", fmt_currency(vf - vp, moneda))
                result_box("Factor (1+i)^n", fmt_number((1 + i) ** n, 6))

        elif incognita == "Valor Presente (VP)":
            with col1:
                vf = money_input("Valor Futuro (VF)", moneda, min_value=0.0, value=12_682.0, step=100.0)
                i = rate_input("Tasa efectiva por período (%)", 2.0)
                n = st.number_input("Número de períodos (n)", min_value=0.0, value=12.0, step=1.0)
            with col2:
                vp = interes_compuesto_valor_presente(vf, i, n)
                metric_card("Valor Presente (VP)", fmt_currency(vp, moneda))
                result_box("Descuento total", fmt_currency(vf - vp, moneda))

        elif incognita == "Tasa de Interés (i)":
            with col1:
                vp = money_input("Valor Presente (VP)", moneda, min_value=0.01, value=10_000.0, step=100.0)
                vf = money_input("Valor Futuro (VF)", moneda, min_value=0.01, value=12_682.0, step=100.0)
                n = st.number_input("Número de períodos (n)", min_value=0.01, value=12.0, step=1.0)
            with col2:
                if vf < vp:
                    st.warning("El monto final es menor que el capital: el resultado es negativo.")
                i = interes_compuesto_tasa(vp, vf, n)
                metric_card("Tasa por período", fmt_percent(i))

        else:
            with col1:
                vp = money_input("Valor Presente (VP)", moneda, min_value=0.01, value=10_000.0, step=100.0)
                vf = money_input("Valor Futuro (VF)", moneda, min_value=0.01, value=12_682.0, step=100.0)
                i = rate_input("Tasa efectiva por período (%)", 2.0, min_value=0.0001)
            with col2:
                if vf < vp:
                    st.warning("El monto final es menor que el capital: el resultado es negativo.")
                n = interes_compuesto_tiempo(vp, vf, i)
                metric_card("Número de períodos", fmt_number(n, 4))

    with tab2:
        st.subheader("Tabla de Capitalización Compuesta")
        col1, col2, col3 = st.columns(3)
        with col1:
            c_t = money_input("Capital (VP)", moneda, min_value=0.0, value=10_000.0, step=100.0, key="ic_c")
        i_t = rate_input("Tasa por período (%)", 2.0, contenedor=col2, key="ic_i")
        n_t = col3.number_input("Número de períodos", min_value=1, max_value=1_200, value=12, step=1, key="ic_n")

        df = tabla_interes_compuesto(c_t, i_t, n_t)
        mostrar_tabla(df, moneda)

        # Comparativa simple vs compuesto
        saldos_simple = [c_t * (1 + i_t * t) for t in range(n_t + 1)]
        saldos_comp = [c_t * (1 + i_t) ** t for t in range(n_t + 1)]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(range(n_t + 1)), y=saldos_simple, name="Interés Simple",
                                  mode="lines+markers", line=dict(color="#f59e0b", dash="dash")))
        fig.add_trace(go.Scatter(x=list(range(n_t + 1)), y=saldos_comp, name="Interés Compuesto",
                                  mode="lines+markers", line=dict(color="#4f46e5")))
        fig.update_layout(title="Simple vs Compuesto", xaxis_title="Período", yaxis_title="Saldo")
        st.plotly_chart(fig)


# ─────────────────────────────────────────────
# MÓDULO 4: ANUALIDADES
# ─────────────────────────────────────────────

def modulo_anualidades(moneda: str):
    st.markdown("### 💳 Anualidades")
    tipo_anualidad = st.radio("Tipo de anualidad", ["Vencida (Ordinaria)", "Anticipada"], horizontal=True)
    anticipada = tipo_anualidad == "Anticipada"
    k = "aa" if anticipada else "av"
    if anticipada:
        calc_vp, calc_vf, calc_cuota = anualidad_vp_anticipada, anualidad_vf_anticipada, anualidad_cuota_anticipada
    else:
        calc_vp, calc_vf, calc_cuota = anualidad_vp_ordinaria, anualidad_vf_ordinaria, anualidad_cuota_ordinaria

    def tasa_y_periodos(seccion: str):
        tasa = rate_input("Tasa efectiva por período (%)", 1.5, key=f"{k}_{seccion}_i")
        n = st.number_input("Número de períodos", min_value=1, max_value=1_200, value=24, step=1,
                            key=f"{k}_{seccion}_n")
        return tasa, n

    tab1, tab2, tab3 = st.tabs(["Valor Presente", "Valor Futuro", "Cuota"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            cuota = money_input("Cuota periódica", moneda, min_value=0.0, value=500.0, step=50.0, key=f"{k}_vp_c")
            tasa, n = tasa_y_periodos("vp")
        with c2:
            vp = calc_vp(cuota, tasa, n)
            metric_card("Valor Presente", fmt_currency(vp, moneda))
            result_box("Total pagado", fmt_currency(cuota * n, moneda))
            result_box("Total intereses", fmt_currency(cuota * n - vp, moneda))

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            cuota = money_input("Cuota periódica", moneda, min_value=0.0, value=500.0, step=50.0, key=f"{k}_vf_c")
            tasa, n = tasa_y_periodos("vf")
        with c2:
            vf = calc_vf(cuota, tasa, n)
            metric_card("Valor Futuro", fmt_currency(vf, moneda))
            result_box("Total aportado", fmt_currency(cuota * n, moneda))
            result_box("Rendimiento total", fmt_currency(vf - cuota * n, moneda))

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            base = st.radio("Calcular cuota desde", ["Valor Presente (VP)", "Valor Futuro (VF)"], key=f"{k}_cuota_base")
            val = money_input("Valor", moneda, min_value=0.0, value=10_000.0, step=100.0, key=f"{k}_cuota_val")
            tasa, n = tasa_y_periodos("cuota")
        with c2:
            if base == "Valor Presente (VP)":
                cuota = calc_cuota(val, tasa, n)
                metric_card("Cuota periódica", fmt_currency(cuota, moneda))
                result_box("Total a pagar", fmt_currency(cuota * n, moneda))
                result_box("Total intereses", fmt_currency(cuota * n - val, moneda))
            else:
                cuota = anualidad_cuota_desde_vf(val, tasa, n, anticipada)
                metric_card("Cuota periódica", fmt_currency(cuota, moneda))
                result_box("Total aportado", fmt_currency(cuota * n, moneda))
                result_box("Rendimiento total", fmt_currency(val - cuota * n, moneda))


# ─────────────────────────────────────────────
# MÓDULO 5: GRADIENTES
# ─────────────────────────────────────────────

def modulo_gradientes(moneda: str):
    st.markdown("### 📐 Gradientes")
    tipo_grad = st.radio("Tipo de gradiente", ["Aritmético", "Geométrico"], horizontal=True)

    col1, col2 = st.columns(2)

    if tipo_grad == "Aritmético":
        st.caption("Las cuotas aumentan o disminuyen en un valor constante G cada período.")

        with col1:
            cuota1 = money_input("Primera cuota (A₁)", moneda, min_value=0.0, value=1_000.0, step=100.0, key="ga_c1")
            g = money_input("Gradiente (G)", moneda, value=100.0, step=50.0, key="ga_g")
            tasa = rate_input("Tasa efectiva por período (%)", 2.0, key="ga_i")
            n = st.number_input("Número de períodos", min_value=1, max_value=1_200, value=12, step=1, key="ga_n")

        with col2:
            vp = gradiente_aritmetico_vp(cuota1, g, tasa, n)
            vf = gradiente_aritmetico_vf(cuota1, g, tasa, n)
            metric_card("Valor Presente (VP)", fmt_currency(vp, moneda))
            metric_card("Valor Futuro (VF)", fmt_currency(vf, moneda))
            result_box("Cuota equivalente uniforme", fmt_currency(anualidad_cuota_ordinaria(vp, tasa, n), moneda))

        df = tabla_gradiente(cuota1, g, n, "aritmetico")
        if df["Cuota"].min() < 0:
            st.warning("Con este gradiente algunas cuotas son negativas.")
        st.markdown("**Flujo de Cuotas**")
        col_a, col_b = st.columns([2, 3])
        with col_a:
            mostrar_tabla(df, moneda)
        with col_b:
            fig = px.bar(df, x="Período", y="Cuota", title="Gradiente Aritmético",
                         color_discrete_sequence=["#4f46e5"])
            st.plotly_chart(fig)

    else:  # Geométrico
        st.caption("Las cuotas crecen en una tasa porcentual constante g cada período.")

        with col1:
            cuota1 = money_input("Primera cuota (A₁)", moneda, min_value=0.0, value=1_000.0, step=100.0, key="gg_c1")
            g = rate_input("Tasa de crecimiento del gradiente (%)", 3.0, min_value=-99.0, step=0.5, key="gg_g")
            tasa = rate_input("Tasa efectiva por período (%)", 2.0, key="gg_i")
            n = st.number_input("Número de períodos", min_value=1, max_value=1_200, value=12, step=1, key="gg_n")

        with col2:
            vp = gradiente_geometrico_vp(cuota1, g, tasa, n)
            vf = gradiente_geometrico_vf(cuota1, g, tasa, n)
            metric_card("Valor Presente (VP)", fmt_currency(vp, moneda))
            metric_card("Valor Futuro (VF)", fmt_currency(vf, moneda))

        df = tabla_gradiente(cuota1, g, n, "geometrico")
        st.markdown("**Flujo de Cuotas**")
        col_a, col_b = st.columns([2, 3])
        with col_a:
            mostrar_tabla(df, moneda)
        with col_b:
            fig = px.bar(df, x="Período", y="Cuota", title="Gradiente Geométrico",
                         color_discrete_sequence=["#059669"])
            st.plotly_chart(fig)


# ─────────────────────────────────────────────
# MÓDULO 6: AMORTIZACIÓN
# ─────────────────────────────────────────────

def modulo_amortizacion(moneda: str):
    st.markdown("### 🏦 Tabla de Amortización")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        capital = money_input("Capital del crédito", moneda, min_value=100.0, value=50_000_000.0, step=1_000_000.0)
    tasa = rate_input("Tasa efectiva por período (%)", 1.5, contenedor=col2, min_value=0.001)
    n_periodos = col3.number_input("Número de cuotas", min_value=1, max_value=1_200, value=36, step=1)
    sistema = col4.selectbox("Sistema", ["Francés (Cuota constante)", "Alemán (Capital constante)", "Americano (Bullet)"])

    tab_tabla, tab_grafica, tab_resumen = st.tabs(["Tabla", "Gráfica", "Resumen"])

    if sistema == "Francés (Cuota constante)":
        df, cuota = amortizacion_frances(capital, tasa, n_periodos)
        cuota_display = cuota
    elif sistema == "Alemán (Capital constante)":
        df = amortizacion_aleman(capital, tasa, n_periodos)
        cuota_display = None
    else:
        df = amortizacion_americano(capital, tasa, n_periodos)
        cuota_display = None

    with tab_tabla:
        if cuota_display:
            st.info(f"**Cuota fija:** {fmt_currency(cuota_display, moneda)}")
        mostrar_tabla(df, moneda)

        descargar_excel(df, "amortizacion.xlsx")

    with tab_grafica:
        df_num = df[df["Período"] != "TOTAL"].copy()
        for col in ["Intereses", "Abono Capital", "Saldo Final", "Cuota Total"]:
            df_num[col] = pd.to_numeric(df_num[col], errors="coerce")
        df_num["Período"] = pd.to_numeric(df_num["Período"], errors="coerce")

        fig1 = go.Figure()
        fig1.add_trace(go.Bar(x=df_num["Período"], y=df_num["Abono Capital"],
                               name="Abono Capital", marker_color="#4f46e5"))
        fig1.add_trace(go.Bar(x=df_num["Período"], y=df_num["Intereses"],
                               name="Intereses", marker_color="#f59e0b"))
        fig1.update_layout(barmode="stack", title="Composición de la Cuota por Período",
                            xaxis_title="Período", yaxis_title="Valor")
        st.plotly_chart(fig1)

        fig2 = px.area(df_num, x="Período", y="Saldo Final",
                       title="Evolución del Saldo de la Deuda",
                       color_discrete_sequence=["#ef4444"])
        st.plotly_chart(fig2)

    with tab_resumen:
        total_row = df[df["Período"] == "TOTAL"].iloc[0]
        total_pagado = pd.to_numeric(total_row["Cuota Total"], errors="coerce")
        total_intereses = pd.to_numeric(total_row["Intereses"], errors="coerce")

        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            metric_card("Capital Financiado", fmt_currency(capital, moneda))
        with col_r2:
            metric_card("Total Intereses", fmt_currency(total_intereses, moneda))
        with col_r3:
            metric_card("Total Pagado", fmt_currency(total_pagado, moneda))

        costo = total_intereses / capital
        result_box("Costo del crédito sobre el capital", fmt_percent(costo, 2))
        result_box("Tasa efectiva por período", fmt_percent(tasa))
        result_box("Número de cuotas", str(n_periodos))


# ─────────────────────────────────────────────
# MÓDULO 7: VPN / TIR
# ─────────────────────────────────────────────

def modulo_vpn_tir(moneda: str):
    st.markdown("### 📉 VPN / TIR — Evaluación de Proyectos")
    col1, col2 = st.columns([1, 2])

    with col1:
        inversion = money_input("Inversión inicial (período 0)", moneda, min_value=0.0, value=10_000_000.0, step=100_000.0)
        n_flujos = st.number_input("Número de períodos de flujo", min_value=1, value=5, step=1, max_value=30)
        tasa_desc = rate_input("Tasa de descuento (%)", 10.0, step=0.5)

        st.markdown("#### Flujos de Caja (períodos 1 a n)")
        flujos_entrada = []
        for i in range(1, n_flujos + 1):
            f = money_input(f"Flujo período {i}", moneda, value=3_000_000.0, step=100_000.0, key=f"flujo_{i}")
            flujos_entrada.append(f)

    flujos_completos = [-inversion] + flujos_entrada

    with col2:
        vpn = calcular_vpn(tasa_desc, flujos_completos)
        tires = calcular_tires(flujos_completos)
        tir = tires[0] if len(tires) == 1 else None
        # Diferencias menores a un centavo se consideran VPN = 0
        indiferente = abs(vpn) < 0.01

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            metric_card("VPN", fmt_currency(vpn, moneda))
        with col_m2:
            if tir is not None:
                metric_card("TIR", fmt_percent(tir))
            else:
                metric_card("TIR", "Múltiple" if tires else "No existe")

        if indiferente:
            st.warning("⚠️ El proyecto es **indiferente** (VPN = 0)")
        elif vpn > 0:
            st.success("✅ El proyecto es **viable** (VPN > 0)")
        else:
            st.error("❌ El proyecto **no es viable** (VPN < 0)")

        if len(tires) > 1:
            st.warning(
                "Los flujos cambian de signo más de una vez y hay varias TIR: "
                + "; ".join(fmt_percent(t, 2) for t in tires)
                + ". Decide con el VPN."
            )
        elif tir is not None:
            signo = "=" if indiferente else (">" if tir > tasa_desc else "<")
            st.caption(f"TIR ({fmt_percent(tir, 2)}) {signo} tasa de descuento ({fmt_percent(tasa_desc, 2)})")

        # Tabla de flujos
        st.markdown("#### Flujos descontados")
        rows = []
        for t, f in enumerate(flujos_completos):
            fd = f / (1 + tasa_desc) ** t
            rows.append({"Período": t, "Flujo de Caja": f, "Flujo Descontado": fd})
        df_flujos = pd.DataFrame(rows)
        mostrar_tabla(df_flujos, moneda)

        # Gráfica de flujos
        fig = go.Figure()
        colores = ["#ef4444" if f < 0 else "#22c55e" for f in flujos_completos]
        fig.add_trace(go.Bar(
            x=list(range(len(flujos_completos))),
            y=flujos_completos,
            marker_color=colores,
            name="Flujo de Caja",
        ))
        fig.update_layout(title="Diagrama de Flujo de Caja", xaxis_title="Período", yaxis_title="Flujo")
        st.plotly_chart(fig)

    # Análisis de sensibilidad VPN
    st.markdown("---")
    st.subheader("Análisis de Sensibilidad del VPN")
    col_s1, col_s2 = st.columns(2)
    tmin = col_s1.number_input("Tasa mínima (%)", min_value=0.0, value=0.0, step=1.0) / 100
    tmax = col_s2.number_input("Tasa máxima (%)", min_value=0.1, value=50.0, step=1.0) / 100

    if tmin >= tmax:
        st.warning("La tasa mínima debe ser menor que la máxima.")
        return

    df_sens = tabla_vpn_sensibilidad(flujos_completos, tmin, tmax, pasos=40)
    fig_sens = px.line(df_sens, x="Tasa (%)", y="VPN",
                       title="VPN en función de la Tasa de Descuento",
                       color_discrete_sequence=["#4f46e5"])
    fig_sens.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="VPN = 0")
    if tir is not None and tmin <= tir <= tmax:
        fig_sens.add_vline(x=tir * 100, line_dash="dot", line_color="green",
                           annotation_text=f"TIR = {fmt_percent(tir, 2)}")
    st.plotly_chart(fig_sens)


# ─────────────────────────────────────────────
# NAVEGACIÓN
# ─────────────────────────────────────────────

MODULOS = {
    "💰 Plan de Ahorro": modulo_plan_ahorro,
    "🔄 Conversión de Tasas": modulo_conversion_tasas,
    "📈 Interés Simple": modulo_interes_simple,
    "📊 Interés Compuesto": modulo_interes_compuesto,
    "💳 Anualidades": modulo_anualidades,
    "📐 Gradientes": modulo_gradientes,
    "🏦 Amortización": modulo_amortizacion,
    "📉 VPN / TIR": modulo_vpn_tir,
}

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/money.png", width=70)
    st.title("Calculadora Financiera")
    st.markdown("---")
    modulo = st.radio("Módulo", list(MODULOS), label_visibility="collapsed")
    st.markdown("---")
    moneda = st.selectbox("Moneda / Prefijo", ["$", "COP", "USD", "EUR", "MXN"])
    st.markdown("<small>© Matemática Financiera</small>", unsafe_allow_html=True)

try:
    MODULOS[modulo](moneda)
except OverflowError:
    st.error("El resultado es demasiado grande para calcularlo. Reduce la tasa o el número de períodos.")
