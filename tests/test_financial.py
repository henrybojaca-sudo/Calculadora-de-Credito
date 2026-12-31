import pytest

from utils import financial as f


@pytest.mark.parametrize("tasa, origen, destino, esperado", [
    (0.12, 1, 12, 0.0094887929),   # anual → mensual
    (0.01, 12, 1, 0.1268250301),   # mensual → anual
    (0.03, 4, 4, 0.03),
])
def test_tasa_equivalente(tasa, origen, destino, esperado):
    assert f.tasa_equivalente(tasa, origen, destino) == pytest.approx(esperado)


@pytest.mark.parametrize("tasa", [0, 0.015])
@pytest.mark.parametrize("anticipada", [False, True])
def test_cuota_desde_vf_es_inversa(tasa, anticipada):
    cuota = f.anualidad_cuota_desde_vf(10_000, tasa, 24, anticipada)
    vf = f.anualidad_vf_anticipada if anticipada else f.anualidad_vf_ordinaria
    assert vf(cuota, tasa, 24) == pytest.approx(10_000)


@pytest.mark.parametrize("g", [-20, 100])
def test_gradientes_contra_suma_directa(g):
    i, n = 0.02, 12
    arit = sum((1000 + g * t) / (1 + i) ** (t + 1) for t in range(n))
    geom = sum(1000 * (1 + g / 1000) ** t / (1 + i) ** (t + 1) for t in range(n))
    assert f.gradiente_aritmetico_vp(1000, g, i, n) == pytest.approx(arit)
    assert f.gradiente_geometrico_vp(1000, g / 1000, i, n) == pytest.approx(geom)


def test_amortizaciones_saldan_la_deuda():
    tablas = [f.amortizacion_frances(1e6, 0.015, 36)[0],
              f.amortizacion_aleman(1e6, 0.015, 36), f.amortizacion_americano(1e6, 0.015, 36)]
    for df in tablas:
        cuerpo, total = df.iloc[:-1], df.iloc[-1]
        assert cuerpo["Saldo Final"].iloc[-1] == pytest.approx(0, abs=1e-4)
        assert cuerpo["Abono Capital"].sum() == pytest.approx(1e6)
        assert cuerpo["Cuota Total"].sum() == pytest.approx(total["Cuota Total"])


def test_tabla_interes_simple_encadena_saldos():
    df = f.tabla_interes_simple(10_000, 0.02, 12)
    assert list(df["Saldo Inicial"][1:]) == pytest.approx(list(df["Saldo Final"][:-1]))


@pytest.mark.parametrize("flujos, esperado", [
    ([-1e7] + [3e6] * 5, [0.1523823712]),
    ([-1000, 10, 10], [-0.8948751220]),
    ([-100, 230, -132], [0.10, 0.20]),
    ([100, 100], []),
    ([0, 0], []),
])
def test_tires(flujos, esperado):
    tires = f.calcular_tires(flujos)
    assert tires == pytest.approx(esperado)
    for t in tires:
        assert f.calcular_vpn(t, flujos) == pytest.approx(0, abs=1e-3)


@pytest.mark.parametrize("n", [1, 2, 216])
@pytest.mark.parametrize("tasa", [0, 0.01])
def test_plan_ahorro_formula_igual_a_tabla(n, tasa):
    tabla = f.plan_ahorro_tabla(5e5, 1e5, tasa, n).iloc[-1]["Valor Final"]
    assert f.plan_ahorro_vf(5e5, 1e5, tasa, n) == pytest.approx(tabla)


def test_ahorro_inicial_gana_interes_todos_los_periodos():
    assert f.plan_ahorro_vf(1e6, 0, 0.01, 12) == pytest.approx(1_126_825.03, abs=0.01)


def test_metas_coherentes_con_la_tabla():
    cuota = f.plan_ahorro_cuota_para_meta(1e8, 1e6, 0.01, 216)
    assert f.plan_ahorro_vf(1e6, cuota, 0.01, 216) == pytest.approx(1e8)
    n = f.plan_ahorro_meses_para_meta(1e8, 0, 1e5, 0.01)
    assert f.plan_ahorro_vf(0, 1e5, 0.01, n - 1) < 1e8 <= f.plan_ahorro_vf(0, 1e5, 0.01, n)
    assert f.plan_ahorro_meses_para_meta(1005, 1000, 0, 0.01) == 1
    assert f.plan_ahorro_meses_para_meta(1000, 1000, 0, 0.01) == 0
    assert f.plan_ahorro_meses_para_meta(1000, 0, 0, 0.01) is None


def test_formato_colombiano():
    assert f.fmt_currency(1234567.891) == "$ 1.234.567,89"
    assert f.fmt_percent(0.126825) == "12,6825%"
