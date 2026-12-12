"""Pruebas del capítulo de entorno y sector: estructura completa, fuentes y valores válidos."""
import pytest

import entorno_sector as e


@pytest.fixture(scope="module")
def datos():
    return e.cargar_entorno()


def test_hay_seis_factores_pestel_con_hechos(datos):
    assert [f["factor"] for f in datos["pestel"]] == ["Político", "Económico", "Social", "Tecnológico", "Ecológico", "Legal"]
    assert all(len(f["items"]) >= 2 for f in datos["pestel"])


def test_cada_hecho_tiene_texto_valores_validos_y_fuentes(datos):
    for f in datos["pestel"]:
        for i in f["items"]:
            assert len(i["texto"]) > 60 and i["efecto"] in e.EFECTOS and i["impacto"] in e.IMPACTOS
            assert i["fuentes"] and all(u.startswith("https://") for u in i["fuentes"]), i["titulo"]


def test_hay_cinco_fuerzas_con_evidencia(datos):
    assert len(datos["porter"]) == 5
    for fz in datos["porter"]:
        assert fz["intensidad"] in e.INTENSIDADES and fz["lectura"]
        assert len(fz["evidencias"]) >= 2
        for ev in fz["evidencias"]:
            assert ev["fuentes"] and all(u.startswith("https://") for u in ev["fuentes"])


def test_resumen_suma_los_hechos(datos):
    total = sum(sum(f[x] for x in e.EFECTOS) for f in e.resumen_pestel(datos))
    assert total == sum(len(f["items"]) for f in datos["pestel"])


def test_intensidades_numericas_y_fuentes_unicas(datos):
    assert set(e.intensidades(datos).values()) <= {1, 2, 3}
    urls = e.fuentes(datos)
    assert len(urls) == len(set(urls)) >= 15
