"""Evolución del Business Model Canvas de Tesla: lectura y cálculo de los cambios entre etapas.

Los textos viven en `data/canvas.json`; las cifras que llevan entre llaves (ratios de I+D, capex, deuda)
se calculan con los estados financieros de la etapa para que el texto no se desactualice.
"""
import json
from pathlib import Path

import numpy as np

import narrativa

RUTA = Path(__file__).parent / "data" / "canvas.json"
CAMBIOS = ("Base", "Nuevo", "Cambia", "Se mantiene")


def cargar_canvas(ruta=RUTA):
    """Lee el JSON con los nueve bloques de cada etapa."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def cifras(m, inicio, fin):
    """Valores que se insertan en los textos de la etapa."""
    p = narrativa.panorama(m, inicio, fin)
    p["deuda_mil_m"] = p["deuda_fin"] / 1000 if np.isfinite(p["deuda_fin"]) else float("nan")
    return p


def texto(bloque, valores):
    """Texto del bloque con sus cifras calculadas (si las lleva)."""
    return bloque["texto"].format(**valores) if bloque.get("datos") else bloque["texto"]


def matriz_cambios(datos):
    """Para cada etapa, cuántos de los nueve bloques son Nuevos, Cambian o Se mantienen."""
    filas = []
    for nombre, etapa in datos["etapas"].items():
        cuentas = {c: 0 for c in CAMBIOS}
        for bloque in etapa["bloques"].values():
            cuentas[bloque["cambio"]] += 1
        filas.append({"etapa": nombre, **cuentas})
    return filas


def fuentes(etapa):
    """Fuentes únicas de una etapa, en el orden en que aparecen."""
    vistas = []
    for bloque in etapa["bloques"].values():
        for url in bloque["fuentes"]:
            if url not in vistas:
                vistas.append(url)
    return vistas
