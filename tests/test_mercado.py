"""Pruebas del mercado por rama: ramas completas, fuentes https y cuotas calculadas."""
import pytest

import mercado
import negocio


@pytest.fixture(scope="module")
def datos():
    return mercado.cargar_mercado()


def test_cubre_las_seis_ramas_del_negocio(datos):
    claves = [r["clave"] for r in negocio.cargar_negocio()["ramas"]]
    assert [r["clave"] for r in datos["ramas"]] == claves


def test_cada_indicador_tiene_valor_y_fuentes_https(datos):
    for r in datos["ramas"]:
        assert len(r["tamano"]) >= 2 and len(r["lectura"]) > 40
        for i in r["tamano"]:
            assert i["valor"] and i["anio"]
            assert i["fuentes"] and all(u.startswith("https://") and "..." not in u for u in i["fuentes"]), i["indicador"]


def test_cuotas_entre_0_y_100_con_fuentes(datos):
    for c in datos["cuotas"]:
        assert 0 < mercado.porcentaje(c) < 100
        assert c["fuentes"] and all(u.startswith("https://") and "..." not in u for u in c["fuentes"])


def test_porcentaje_con_numerador_y_denominador():
    assert mercado.porcentaje({"numerador": 150, "denominador": 15000}) == pytest.approx(1.0)
    assert mercado.porcentaje({"valor_pct": 10}) == 10.0


def test_fuentes_unicas(datos):
    f = mercado.fuentes(datos)
    assert len(f) == len(set(f)) >= 12
