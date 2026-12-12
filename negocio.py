"""Datos cualitativos y comparativos del capítulo de negocio: ramas, rivales, FODA y segmentos."""
import json
from pathlib import Path

import pandas as pd

RUTA_NEGOCIO = Path(__file__).parent / "data" / "negocio.json"
CUADRANTES = ["Fortalezas", "Debilidades", "Oportunidades", "Amenazas"]


def cargar_negocio(ruta=RUTA_NEGOCIO):
    """Lee el archivo JSON con ramas, rivales, FODA y segmentos (cada dato lleva su fuente)."""
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def fuentes(dato):
    """Recorre el contenido y devuelve todas las URL de las claves «fuente» y «segmentos_fuente»."""
    if isinstance(dato, dict):
        for clave, valor in dato.items():
            if clave in ("fuente", "segmentos_fuente", "lineas_2025_fuente"):
                yield valor
            else:
                yield from fuentes(valor)
    elif isinstance(dato, list):
        for elemento in dato:
            yield from fuentes(elemento)


def segmentos(datos):
    """Tabla anual por segmento con margen bruto."""
    tabla = pd.DataFrame(datos["segmentos"])
    tabla["margen_bruto"] = tabla["utilidad_bruta"] / tabla["ingresos"]
    return tabla


def peso_en_utilidad_bruta(tabla, anio):
    """Qué parte de la utilidad bruta total aportó cada segmento en un año."""
    del_anio = tabla[tabla["anio"] == anio].set_index("segmento")["utilidad_bruta"]
    return del_anio / del_anio.sum()


PREFIJOS = {"Fortalezas": "F", "Debilidades": "D", "Oportunidades": "O", "Amenazas": "A"}
# Tipo de estrategia -> (nombre, cuadrantes que cruza)
TIPOS = {
    "FO": ("Max-Max", "Fortalezas", "Oportunidades", "Usar lo fuerte para aprovechar lo que se abre."),
    "DO": ("Min-Max", "Debilidades", "Oportunidades", "Reducir una debilidad apoyándose en una oportunidad."),
    "FA": ("Max-Min", "Fortalezas", "Amenazas", "Usar lo fuerte para neutralizar una amenaza."),
    "DA": ("Min-Min", "Debilidades", "Amenazas", "Defenderse: que una debilidad no se vuelva una amenaza real."),
}


def foda_con_ids(datos):
    """Cada punto del FODA con un código (F1, D2, O3, A4...) para que las estrategias indiquen qué cruzan."""
    puntos = {}
    for cuadrante, prefijo in PREFIJOS.items():
        for i, punto in enumerate(datos["foda"][cuadrante], start=1):
            puntos[f"{prefijo}{i}"] = {**punto, "cuadrante": cuadrante}
    return puntos
