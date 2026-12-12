"""Entorno externo (PESTEL) y estructura del sector (cinco fuerzas de Porter) de Tesla.

Los textos y fuentes viven en `data/entorno.json`; este módulo solo los lee y resume.
"""
import json
from pathlib import Path

RUTA = Path(__file__).parent / "data" / "entorno.json"
EFECTOS = ("Oportunidad", "Mixto", "Amenaza")
IMPACTOS = ("Bajo", "Medio", "Alto")
INTENSIDADES = ("Baja", "Media", "Alta")


def cargar_entorno(ruta=RUTA):
    """Lee el JSON con los seis factores PESTEL y las cinco fuerzas."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def resumen_pestel(datos):
    """Cuántos hechos de cada factor son oportunidad, mixtos o amenaza."""
    filas = []
    for factor in datos["pestel"]:
        cuentas = {e: 0 for e in EFECTOS}
        for item in factor["items"]:
            cuentas[item["efecto"]] += 1
        filas.append({"factor": factor["factor"], **cuentas})
    return filas


def intensidades(datos):
    """Intensidad de cada fuerza de Porter como número (1 baja, 2 media, 3 alta)."""
    return {f["fuerza"]: INTENSIDADES.index(f["intensidad"]) + 1 for f in datos["porter"]}


def fuentes(datos):
    """Todas las fuentes únicas del capítulo, en orden de aparición."""
    vistas = []
    for factor in datos["pestel"]:
        for item in factor["items"]:
            vistas += [u for u in item["fuentes"] if u not in vistas]
    for fuerza in datos["porter"]:
        for ev in fuerza["evidencias"]:
            vistas += [u for u in ev["fuentes"] if u not in vistas]
    return vistas
