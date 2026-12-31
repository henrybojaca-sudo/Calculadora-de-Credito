from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")
MODULOS = ["💰 Plan de Ahorro", "🔄 Conversión de Tasas", "📈 Interés Simple", "📊 Interés Compuesto",
           "💳 Anualidades", "📐 Gradientes", "🏦 Amortización", "📉 VPN / TIR"]


def abrir(modulo=MODULOS[0]):
    at = AppTest.from_file(APP, default_timeout=60).run()
    return at.sidebar.radio[0].set_value(modulo).run()


def widget(widgets, label):
    return next(w for w in widgets if w.label == label)


def texto(at):
    return " ".join(m.value for m in at.markdown)


@pytest.mark.parametrize("modulo", MODULOS)
def test_cada_opcion_de_cada_modulo_abre(modulo):
    at = abrir(modulo)
    assert not at.exception
    for tipo in ("radio", "selectbox"):
        for idx, w in enumerate(getattr(at.main, tipo)):
            for opcion in w.options:
                at = abrir(modulo)
                getattr(at.main, tipo)[idx].set_value(opcion).run()
                assert not at.exception, (w.label, opcion)


def test_tasa_equivalente_anual_a_mensual():
    assert "0,948879%" in texto(abrir("🔄 Conversión de Tasas"))


def test_cuota_cero_en_calculadora_de_metas():
    at = abrir()
    widget(at.number_input, "Cuota periódica").set_value(0.0).run()
    widget(at.radio, "Calcular").set_value("Tiempo para alcanzar una meta").run()
    assert not at.exception
    assert "No es posible" in at.error[0].value


def test_resumen_anual_sin_simbolo_en_anio_y_con_moneda():
    at = abrir()
    widget(at.selectbox, "Moneda / Prefijo").set_value("USD").run()
    widget(at.selectbox, "Período de pago").set_value("Trimestral").run()
    df = at.dataframe[0].value
    assert len(df) == 18
    assert df["Año"].iloc[0] == "1"
    assert df["Total Aportado"].iloc[0] == "USD 400.000,00"


def test_desbordamiento_muestra_mensaje():
    at = abrir("📊 Interés Compuesto")
    widget(at.number_input, "Número de períodos (n)").set_value(1e6).run()
    assert not at.exception
    assert "demasiado grande" in at.error[0].value


def test_varias_tir():
    at = abrir("📉 VPN / TIR")
    widget(at.number_input, "Inversión inicial (período 0)").set_value(100.0)
    widget(at.number_input, "Número de períodos de flujo").set_value(2).run()
    at.number_input(key="flujo_1").set_value(230.0)
    at.number_input(key="flujo_2").set_value(-132.0).run()
    assert "Múltiple" in texto(at)
