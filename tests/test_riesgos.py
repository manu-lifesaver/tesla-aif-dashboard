"""Pruebas de la matriz de riesgos: referencias válidas, valores permitidos y puntajes."""
import pytest

import riesgos


@pytest.fixture(scope="module")
def datos():
    return riesgos.cargar_riesgos()


def test_cada_riesgo_tiene_campos_y_fuentes(datos):
    assert len(datos["riesgos"]) >= 6
    for r in datos["riesgos"]:
        assert r["probabilidad"] in riesgos.PROBABILIDADES and r["impacto"] in riesgos.IMPACTO_NUM
        assert r["estado"] in ("Ya ocurrió", "Posible")
        assert len(r["por_que"]) > 40 and len(r["indicador"]) > 20
        assert r["fuentes"] and all(u.startswith("https://") for u in r["fuentes"])


def test_ya_presente_equivale_a_ya_ocurrio(datos):
    for r in datos["riesgos"]:
        assert (r["probabilidad"] == "Ya presente") == (r["estado"] == "Ya ocurrió")


def test_puntaje_ordenado_de_mayor_a_menor(datos):
    p = [r["puntaje"] for r in datos["riesgos"]]
    assert p == sorted(p, reverse=True)


def test_titulos_unicos_y_coordenadas_sin_empalme(datos):
    titulos = [r["titulo"] for r in datos["riesgos"]]
    assert len(titulos) == len(set(titulos))
    pos = riesgos.coordenadas(datos["riesgos"])
    assert len(set(pos)) == len(pos)
