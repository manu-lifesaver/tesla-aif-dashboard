"""Pruebas del resumen ejecutivo: cifras coherentes con los módulos de origen."""
import numpy as np
import pandas as pd
import pytest

import metricas
import pares
import resumen
import valuacion
from pathlib import Path

RAIZ = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def datos():
    estados = pd.read_csv(valuacion.RUTA_ESTADOS)
    m = metricas.calcular(metricas.cargar_datos(RAIZ / "data" / "estados_financieros_trimestrales.csv"))
    return m, estados


def test_cifras_basicas(datos):
    m, estados = datos
    c = resumen.cifras(m, estados)
    assert c["ventas_12m"] == pytest.approx(m.ttm["ingresos_totales"].iloc[-1])
    assert c["margen_max"] >= c["margen_hoy"]
    assert c["valuacion"] is None and c["pares"] is None
    assert len(c["riesgos_top"]) == 3 and c["riesgos_top"][0]["puntaje"] >= c["riesgos_top"][2]["puntaje"]
    assert c["riesgos_presentes"] <= c["riesgos_total"]
    assert len(c["cuotas"]) == 4


def test_conclusiones_dependen_de_las_cifras(datos):
    import copy
    from capitulos import resumen as cap
    m, estados = datos
    c = resumen.cifras(m, estados, valuacion.cargar_precio(), valuacion.cargar_acciones(), pares.cargar_pares())
    base = " ".join(cap._conclusiones(c))
    assert "por debajo de su máximo" in base
    cima = copy.deepcopy(c)
    cima["margen_hoy"] = cima["margen_max"]
    assert "en su máximo histórico" in " ".join(cap._conclusiones(cima))
    mayor = copy.deepcopy(c)
    mayor["valuacion"]["crec_ref"] = mayor["valuacion"]["requerido"] + 0.1
    assert "menos que la variación" in " ".join(cap._conclusiones(mayor))
    assert "Estados financieros al cierre de" in cap._fechas(c)


def test_flujo_libre_acumulado_es_operativo_menos_capex(datos):
    m, estados = datos
    c = resumen.cifras(m, estados)
    assert c["fcf_acum"] == pytest.approx(c["feo_acum"] - c["capex_acum"])


def test_valuacion_y_pares_con_datos_reales(datos):
    m, estados = datos
    c = resumen.cifras(m, estados, valuacion.cargar_precio(), valuacion.cargar_acciones(), pares.cargar_pares())
    v = c["valuacion"]
    assert v["requerido"] > 0 and v["mult"]["capitalizacion"] > 0
    for x in c["pares"].values():
        assert 1 <= x["puesto"] <= x["de"]
