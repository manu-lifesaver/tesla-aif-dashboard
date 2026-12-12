"""Pruebas del registro de actividades: áreas válidas, horas positivas y totales coherentes."""
import pytest

import resumen_horas


def test_cada_actividad_tiene_area_valida_y_horas_positivas():
    df, _ = resumen_horas.resumen()
    assert set(df["area_babok"]) <= set(resumen_horas.AREAS)
    assert (df["horas"] > 0).all()
    assert set(df["tipo_horas"]) <= {"estimada", "medida", "por_commits"}


def test_el_resumen_suma_las_horas_del_registro():
    df, por_area = resumen_horas.resumen()
    assert por_area["horas"].sum() == pytest.approx(df["horas"].sum())
    assert list(por_area.index) == resumen_horas.AREAS
