"""Matriz de riesgos de Tesla: probabilidad por impacto, con el indicador a vigilar de cada uno.

El impacto y las fuentes se toman de `data/entorno.json` (campo `ref`); la probabilidad y el indicador viven en
`data/riesgos.json`.
"""
import json
from pathlib import Path

import entorno_sector

RUTA = Path(__file__).parent / "data" / "riesgos.json"
PROBABILIDADES = ("Baja", "Media", "Alta", "Ya presente")
IMPACTO_NUM = {"Bajo": 1, "Medio": 2, "Alto": 3}


def cargar_riesgos(ruta=RUTA, datos_entorno=None):
    """Riesgos con título, factor, impacto y fuentes tomados del entorno, y su puntaje."""
    with open(ruta, encoding="utf-8") as archivo:
        crudo = json.load(archivo)
    entorno = datos_entorno or entorno_sector.cargar_entorno()
    hechos = {i["titulo"]: (f["factor"], i) for f in entorno["pestel"] for i in f["items"]}
    riesgos = []
    for r in crudo["riesgos"]:
        factor, item = hechos[r["ref"]]
        riesgos.append({**r, "titulo": r["ref"], "factor": factor, "impacto": item["impacto"],
                        "fuentes": item["fuentes"],
                        "puntaje": IMPACTO_NUM[item["impacto"]] * (PROBABILIDADES.index(r["probabilidad"]) + 1)})
    return {**crudo, "riesgos": sorted(riesgos, key=lambda r: -r["puntaje"])}


def coordenadas(riesgos):
    """Posición de cada riesgo en la matriz; los que comparten celda se reparten en vertical."""
    ocupadas = {}
    salida = []
    for r in riesgos:
        x, y = PROBABILIDADES.index(r["probabilidad"]), IMPACTO_NUM[r["impacto"]] - 1
        n = ocupadas.get((x, y), 0)
        ocupadas[(x, y)] = n + 1
        salida.append((x, y + 0.28 - 0.2 * n))
    return salida
