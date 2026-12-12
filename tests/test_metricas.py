"""Pruebas de metricas.py con los datos reales del CSV."""
from pathlib import Path

import pandas as pd
import pytest

import metricas

RUTA_CSV = Path(__file__).parent.parent / "data" / "estados_financieros_trimestrales.csv"


@pytest.fixture(name="resultados", scope="module")
def fixture_resultados():
    """Métricas calculadas una sola vez para todas las pruebas."""
    return metricas.calcular(metricas.cargar_datos(RUTA_CSV))


def test_sin_trimestres_duplicados(resultados):
    assert resultados.df.index.is_unique


def test_q4_se_obtiene_del_ano_menos_tres_trimestres(resultados):
    assert resultados.df.loc["2025-12-31", "ingresos_totales"] == pytest.approx(24901)


def test_suma_de_trimestres_igual_al_ano(resultados):
    assert resultados.df.loc["2025", "ingresos_totales"].sum() == pytest.approx(94827)


def test_dupont_coincide_con_roe(resultados):
    producto = (resultados.rent_ttm["margen_neto"]
                * resultados.eficiencia["rotacion_activos"]
                * resultados.eficiencia["multiplicador_capital"])
    diferencia = (producto - resultados.eficiencia["roe"]).abs().max()
    assert diferencia == pytest.approx(0, abs=1e-9)


def test_conversion_de_caja_vacia_con_perdida(resultados):
    # En 2015 Tesla tuvo pérdida neta: el cociente no tiene lectura
    assert pd.isna(resultados.caja_ttm.loc["2015-12-31", "conversion_caja"])


def test_crecimiento_vacio_si_la_base_no_es_positiva():
    serie = pd.Series([-10.0, 5.0, 10.0])
    resultado = metricas.crecimiento_pct(serie, 1)
    assert pd.isna(resultado.iloc[1])
    assert resultado.iloc[2] == pytest.approx(1.0)


def test_cagr_de_ingresos(resultados):
    cagr, anio_inicial, anio_final = metricas.cagr_ingresos(resultados)
    assert (anio_inicial, anio_final) == (2010, 2025)
    assert cagr == pytest.approx(0.563, abs=0.001)


def test_hallazgos_del_ultimo_trimestre(resultados):
    codigos = [c for c, _ in metricas.hallazgos(resultados, pd.Timestamp("2026-09-30"))]
    assert codigos == ["H1", "H3", "H4"]


def test_hallazgos_sin_historia_suficiente(resultados):
    assert metricas.hallazgos(resultados, resultados.df.index[2]) == []


def test_tabla_metricas_cambia_entre_trimestral_y_ttm(resultados):
    con_ttm = metricas.tabla_metricas(resultados, usar_ttm=True)
    sin_ttm = metricas.tabla_metricas(resultados, usar_ttm=False)
    assert list(con_ttm.columns) == list(sin_ttm.columns)
    fecha = pd.Timestamp("2026-09-30")
    assert con_ttm.loc[fecha, "margen_operativo"] != sin_ttm.loc[fecha, "margen_operativo"]


def test_cada_trimestre_tiene_etapa(resultados):
    etapas = {metricas.etapa_de(fecha) for fecha in resultados.df.index}
    assert "Sin etapa" not in etapas
    assert len(etapas) == 5


def test_financiamiento_acumulado_coincide_con_la_suma(resultados):
    final = metricas.financiamiento(resultados).iloc[-1]
    assert final["feo_acum"] == pytest.approx(resultados.df["flujo_operativo"].sum())
    assert final["fcf_acum"] == pytest.approx(final["feo_acum"] - final["capex_acum"])


def test_cobertura_vacia_si_la_operacion_consume_caja(resultados):
    resumen = metricas.resumen_por_etapa(resultados)
    assert pd.isna(resumen.loc["1. Probar la idea", "cobertura_capex"])
    assert resumen.loc["4. Escala global", "cobertura_capex"] > 1


def test_eventos_tienen_fuente():
    eventos = pd.read_csv(RUTA_CSV.parent / "linea_de_tiempo.csv")
    assert eventos["fuente"].str.startswith("http").all()
