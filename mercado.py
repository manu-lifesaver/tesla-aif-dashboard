"""Tamaño del mercado de cada rama de Tesla y su parte donde se puede medir.

Los datos viven en `data/mercado.json`; cada indicador y cada cuota llevan sus fuentes.
"""
import json
from pathlib import Path

RUTA = Path(__file__).parent / "data" / "mercado.json"


def cargar_mercado(ruta=RUTA):
    """Lee el JSON de mercado."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def porcentaje(cuota):
    """Parte de Tesla en %: el dato directo o numerador / denominador."""
    if "valor_pct" in cuota:
        return float(cuota["valor_pct"])
    return 100 * cuota["numerador"] / cuota["denominador"]


def fuentes(datos):
    """Fuentes únicas, en orden de aparición."""
    vistas = []
    for rama in datos["ramas"]:
        for ind in rama["tamano"]:
            vistas += [u for u in ind["fuentes"] if u not in vistas]
        vistas += [u for u in rama.get("tesla_fuentes", []) if u not in vistas]
    for cuota in datos["cuotas"]:
        vistas += [u for u in cuota["fuentes"] if u not in vistas]
    return vistas
