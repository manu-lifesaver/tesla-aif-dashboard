"""Pruebas del texto narrativo por etapa: cifras coherentes con los datos y sin valores vacíos."""
import re

import pytest

import metricas
import narrativa


@pytest.fixture(scope="module")
def m():
    return metricas.calcular(metricas.cargar_datos("data/estados_financieros_trimestrales.csv"))


def test_hay_texto_para_cada_etapa_sin_valores_vacios(m):
    for inicio, fin, nombre, _ in metricas.ETAPAS:
        for texto in narrativa.narrativa(m, inicio, fin, nombre):
            assert len(texto) > 200
            assert not re.search(r"\b(nan|none|inf)\b", texto.lower()), nombre


def test_escala_global_alcanza_su_maximo_en_2022(m):
    p = narrativa.panorama(m, "2020-01-01", "2023-12-31")
    assert p["periodo_margen_max"] == "2022-Q4"
    assert p["margen_max"] == pytest.approx(0.168, abs=1e-3)
    assert p["veces"] == pytest.approx(3.94, abs=0.05)
    assert p["cobertura"] == pytest.approx(1.77, abs=0.01)


def test_produccion_masiva_cruza_el_equilibrio_de_caja(m):
    a = narrativa.panorama(m, "2017-01-01", "2019-12-31")["por_anio"]
    assert a.loc[2018, "flujo_operativo"] == pytest.approx(a.loc[2018, "capex"], rel=0.05)
    assert a.loc[2019, "flujo_operativo"] > a.loc[2019, "capex"]


def test_etapa_en_curso_usa_el_ultimo_trimestre(m):
    p = narrativa.panorama(m, "2024-01-01", "2026-12-31")
    assert p["periodo_fin"] == m.df["periodo"].iloc[-1]
    assert p["margen_max_previo"] > p["margen_fin"]


def test_acumulados_coinciden_con_el_resumen_por_etapa(m):
    resumen = metricas.resumen_por_etapa(m)
    for inicio, fin, nombre, _ in metricas.ETAPAS:
        p = narrativa.panorama(m, inicio, fin)
        assert p["neta_acum"] == pytest.approx(resumen.loc[nombre, "utilidad_neta"])
        assert p["flujo_libre_acum"] == pytest.approx(resumen.loc[nombre, "flujo_libre"])
