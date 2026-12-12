"""Pruebas de la valuación: fórmulas con valores conocidos y manejo de denominadores no positivos."""
import numpy as np
import pandas as pd
import pytest

import valuacion as v


def test_crecimiento_requerido_iguala_el_valor_de_hoy_con_la_cotizacion():
    cap, ventas, m, p, r, n = 1000.0, 100.0, 0.10, 30, 0.10, 5
    g = v.crecimiento_requerido(cap, ventas, m, p, r, n)
    assert v.escenario(cap, ventas, g, m, p, r, n)["valor_hoy"] == pytest.approx(cap)


def test_escenario_con_valores_conocidos():
    e = v.escenario(1000, 100, 0.0, 0.10, 30, 0.10, 1)  # futura = 100*1*0.1*30 = 300
    assert e["capitalizacion_futura"] == pytest.approx(300)
    assert e["frente_a_cotizacion"] == pytest.approx(300 / 1.1 / 1000 - 1)


def test_crecimiento_requerido_vacio_si_hay_datos_no_positivos():
    assert np.isnan(v.crecimiento_requerido(1000, 100, -0.1, 30, 0.1, 5))


def test_multiplos_vacios_con_utilidad_negativa():
    c = {"ventas": 100, "utilidad_neta": -5, "flujo_libre": 10, "deuda": 20, "efectivo": 30, "capital": 50}
    m = v.multiplos(10, 100, c)  # capitalización 1000
    assert m["capitalizacion"] == 1000 and m["valor_empresa"] == 990
    assert m["precio_ventas"] == 10 and np.isnan(m["precio_utilidad"]) and m["precio_flujo_libre"] == 100


def test_cifras_sec_suma_cuatro_trimestres():
    df = pd.DataFrame({"periodo": list("abcde"), "ingresos_totales": [1, 2, 3, 4, 5], "utilidad_neta": [1] * 5,
                       "flujo_operativo": [10] * 5, "capex": [4] * 5, "deuda_total": [7] * 5,
                       "efectivo_e_inversiones": [9] * 5, "capital_contable": [3] * 5})
    c = v.cifras_sec(df)
    assert c["ventas"] == 14 and c["flujo_libre"] == 24 and c["periodo"] == "e"


def test_historia_anual_con_datos_reales():
    h = v.historia_anual(pd.read_csv(v.RUTA_ESTADOS))
    assert h["crecimiento"].iloc[1:].notna().all() and (h["ingresos_totales"] > 0).all()


def test_sin_archivos_devuelve_none(tmp_path):
    assert v.cargar_precio(tmp_path / "x.csv") is None and v.cargar_acciones(tmp_path / "x.json") is None
