"""Pruebas del canvas por etapa: estructura completa, fuentes y cifras calculadas sin valores vacíos."""
import re

import pytest

import metricas
import modelo_negocio


@pytest.fixture(scope="module")
def m():
    return metricas.calcular(metricas.cargar_datos("data/estados_financieros_trimestrales.csv"))


@pytest.fixture(scope="module")
def datos():
    return modelo_negocio.cargar_canvas()


def test_las_etapas_coinciden_con_las_de_metricas(datos):
    assert list(datos["etapas"]) == [nombre for _, _, nombre, _ in metricas.ETAPAS]


def test_cada_etapa_tiene_los_nueve_bloques(datos):
    claves = [b["clave"] for b in datos["bloques"]]
    assert len(claves) == 9 and len(set(claves)) == 9
    for nombre, etapa in datos["etapas"].items():
        assert set(etapa["bloques"]) == set(claves), nombre


def test_cada_bloque_tiene_texto_cambio_y_fuentes_https(datos):
    for nombre, etapa in datos["etapas"].items():
        for clave, b in etapa["bloques"].items():
            assert len(b["texto"]) > 40 and b["resumen"], (nombre, clave)
            assert b["cambio"] in modelo_negocio.CAMBIOS, (nombre, clave)
            assert b["fuentes"] and all(u.startswith("https://") for u in b["fuentes"]), (nombre, clave)


def test_solo_la_primera_etapa_es_punto_de_partida(datos):
    primera, *otras = datos["etapas"].values()
    assert {b["cambio"] for b in primera["bloques"].values()} == {"Base"}
    for etapa in otras:
        assert "Base" not in {b["cambio"] for b in etapa["bloques"].values()}


def test_las_cuentas_de_cambios_suman_nueve(datos):
    for fila in modelo_negocio.matriz_cambios(datos):
        assert sum(fila[c] for c in modelo_negocio.CAMBIOS) == 9


def test_textos_con_cifras_se_calculan_sin_valores_vacios(datos, m):
    for inicio, fin, nombre, _ in metricas.ETAPAS:
        valores = modelo_negocio.cifras(m, inicio, fin)
        for clave, b in datos["etapas"][nombre]["bloques"].items():
            t = modelo_negocio.texto(b, valores)
            assert "{" not in t and not re.search(r"\b(nan|none|inf)\b", t.lower()), (nombre, clave, t)


def test_cada_bloque_con_llaves_declara_que_lleva_datos(datos):
    for etapa in datos["etapas"].values():
        for b in etapa["bloques"].values():
            assert ("{" in b["texto"]) == bool(b.get("datos"))


def test_fuentes_de_la_etapa_son_unicas(datos):
    for etapa in datos["etapas"].values():
        urls = modelo_negocio.fuentes(etapa)
        assert len(urls) == len(set(urls)) >= 4
