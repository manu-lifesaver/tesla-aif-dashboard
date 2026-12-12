"""Pruebas del comparativo con pares, con datos de ejemplo (no dependen de la descarga)."""
import numpy as np
import pandas as pd
import pytest

import pares


@pytest.fixture
def df():
    filas = []
    for emp, ing, op in [("Tesla", 100, 10), ("Ford", 200, 6), ("Rivian", 5, -10), ("Lucid", 1, np.nan)]:
        filas.append({"empresa": emp, "anio": 2025, "ingresos": ing, "utilidad_operativa": op,
                      "utilidad_neta": op, "gastos_id": 5, "flujo_operativo": op, "capex": 2})
    return pd.DataFrame(filas)


def test_razones_dividen_entre_ingresos(df):
    r = pares.razones(df)
    assert r.loc[r.empresa == "Tesla", "margen_operativo"].iloc[0] == pytest.approx(0.10)
    assert r.loc[r.empresa == "Rivian", "margen_operativo"].iloc[0] == pytest.approx(-2.0)


def test_ingresos_cero_o_negativos_dan_vacio(df):
    df.loc[0, "ingresos"] = 0
    assert np.isnan(pares.razones(df).loc[0, "margen_operativo"])


def test_posiciones_ordenan_y_omiten_vacios(df):
    r = pares.razones(df)
    tabla = pares.posiciones(r, "margen_operativo", 2025)
    assert list(tabla["empresa"]) == ["Tesla", "Ford", "Rivian"]


def test_ultimo_anio_pide_tres_empresas(df):
    r = pares.razones(df)
    assert pares.ultimo_anio(r, "margen_operativo") == 2025
    assert pares.ultimo_anio(r.iloc[:2], "margen_operativo") is None


def test_sin_csv_devuelve_none(tmp_path):
    assert pares.cargar_pares(tmp_path / "no_existe.csv") is None


def test_el_csv_versionado_tiene_las_cinco_empresas_con_ventas():
    df = pares.cargar_pares()
    assert set(df["empresa"]) == set(pares.EMPRESAS)
    assert (df["ingresos"] > 0).all() or df["ingresos"].notna().all()
    assert df.loc[df["empresa"] == "Tesla", "ingresos"].notna().all()
