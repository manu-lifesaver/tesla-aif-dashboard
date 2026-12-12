"""Comparativo de Tesla con pares que reportan a la SEC: razones anuales sobre ventas."""
from pathlib import Path

import numpy as np
import pandas as pd

RUTA = Path(__file__).parent / "data" / "pares_anuales.csv"
EMPRESAS = ["Tesla", "General Motors", "Ford", "Rivian", "Lucid"]
RAZONES = {
    "margen_operativo": ("Margen operativo", "utilidad_operativa"),
    "margen_neto": ("Margen neto", "utilidad_neta"),
    "id_ventas": ("Investigación y desarrollo / ventas", "gastos_id"),
    "capex_ventas": ("Inversión en activos (capex) / ventas", "capex"),
    "flujo_ventas": ("Flujo operativo / ventas", "flujo_operativo"),
}


def cargar_pares(ruta=RUTA):
    """Lee el CSV de pares; devuelve None si todavía no se generó."""
    ruta = Path(ruta)
    return pd.read_csv(ruta) if ruta.exists() else None


def razones(df):
    """Añade cada razón como columna: partida / ingresos (vacía si falta alguna)."""
    salida = df.copy()
    ventas = salida["ingresos"].where(salida["ingresos"] > 0)
    for clave, (_, columna) in RAZONES.items():
        salida[clave] = np.where(ventas.notna(), salida[columna] / ventas, np.nan)
    return salida


def ultimo_anio(df, clave):
    """Último año en que al menos tres empresas tienen la razón calculada."""
    con_dato = df.dropna(subset=[clave]).groupby("anio")["empresa"].nunique()
    validos = con_dato[con_dato >= 3]
    return int(validos.index.max()) if len(validos) else None


def posiciones(df, clave, anio):
    """Empresas con dato en ese año, de mayor a menor valor de la razón."""
    del_anio = df[(df["anio"] == anio)].dropna(subset=[clave])
    return del_anio.sort_values(clave, ascending=False)[["empresa", clave]].reset_index(drop=True)
