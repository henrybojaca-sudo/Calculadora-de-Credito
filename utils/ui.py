"""Componentes de interfaz y formato compartidos por todos los módulos."""

import io
from numbers import Real

import pandas as pd
import streamlit as st

from utils.financial import fmt_currency, fmt_number

# Columnas que son conteos, no dinero: no llevan símbolo de moneda.
COLUMNAS_CONTEO = {"Período", "Año"}
MIME_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def metric_card(label: str, value: str):
    st.markdown(f"""
    <div class="metric-card">
        <h3>{label}</h3>
        <h2>{value}</h2>
    </div>""", unsafe_allow_html=True)


def result_box(label: str, value: str):
    st.markdown(f"""
    <div class="result-box">
        <strong>{label}:</strong> {value}
    </div>""", unsafe_allow_html=True)


def fmt_df(df: pd.DataFrame, moneda: str = "$") -> pd.DataFrame:
    """Copia del dataframe con los montos en formato colombiano."""
    def celda(x):
        return fmt_currency(x, moneda) if isinstance(x, Real) else x

    df2 = df.copy()
    for col in df2.columns:
        # Texto en todas las celdas: la fila "TOTAL" mezcla tipos y Arrow no lo admite.
        df2[col] = df2[col].map(str if col in COLUMNAS_CONTEO else celda)
    return df2


def mostrar_tabla(df: pd.DataFrame, moneda: str = "$"):
    st.dataframe(fmt_df(df, moneda), hide_index=True)


def money_input(label: str, moneda: str = "$", **kwargs) -> float:
    """number_input monetario con el valor en formato colombiano debajo."""
    val = st.number_input(label, **kwargs)
    st.caption(fmt_currency(val, moneda))
    return val


def rate_input(label: str, value: float, *, contenedor=None, min_value: float = 0.0,
               step: float = 0.1, **kwargs) -> float:
    """Pide una tasa en porcentaje y la devuelve en decimal."""
    ctx = contenedor if contenedor is not None else st
    return ctx.number_input(
        label, min_value=min_value, value=value, step=step, format="%.4f", **kwargs
    ) / 100


def descargar_excel(df: pd.DataFrame, archivo: str):
    buf = io.BytesIO()
    df.to_excel(buf, index=False, engine="openpyxl")
    st.download_button("⬇️ Descargar Excel", buf.getvalue(), archivo, MIME_EXCEL)


__all__ = [
    "metric_card", "result_box", "fmt_df", "mostrar_tabla", "money_input",
    "rate_input", "descargar_excel", "fmt_currency", "fmt_number",
]
