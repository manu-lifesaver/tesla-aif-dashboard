"""Valuación descriptiva de Tesla: múltiplos de la cotización y qué tendría que pasar para justificarla.

No es una recomendación: los escenarios son supuestos explícitos que la persona puede cambiar.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).parent
RUTA_PRECIO = RAIZ / "data" / "precio_tsla.csv"
RUTA_ACCIONES = RAIZ / "data" / "acciones_tsla.json"
RUTA_ESTADOS = RAIZ / "data" / "estados_financieros_trimestrales.csv"


def cargar_precio(ruta=RUTA_PRECIO):
    """Cierres diarios (fecha, cierre) o None si todavía no se descargaron."""
    ruta = Path(ruta)
    if not ruta.exists():
        return None
    df = pd.read_csv(ruta, parse_dates=["fecha"])
    return df.dropna(subset=["cierre"]).sort_values("fecha").reset_index(drop=True)


def cargar_acciones(ruta=RUTA_ACCIONES):
    """Acciones en circulación según el último reporte ante la SEC, o None."""
    ruta = Path(ruta)
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


def cifras_sec(estados):
    """Resultados de los últimos 12 meses y balance del último trimestre (millones de USD)."""
    ultimos = estados.tail(4)
    ultimo = estados.iloc[-1]
    flujo, capex = ultimos["flujo_operativo"].sum(), ultimos["capex"].sum()
    return {"periodo": ultimo["periodo"], "ventas": ultimos["ingresos_totales"].sum(),
            "utilidad_neta": ultimos["utilidad_neta"].sum(), "flujo_libre": flujo - capex,
            "deuda": ultimo["deuda_total"], "efectivo": ultimo["efectivo_e_inversiones"],
            "capital": ultimo["capital_contable"]}


def _cociente(numerador, denominador):
    return numerador / denominador if denominador and denominador > 0 and numerador > 0 else float("nan")


def multiplos(precio, acciones_millones, c):
    """Capitalización, valor de empresa y múltiplos; vacío cuando el denominador no es positivo."""
    cap = precio * acciones_millones
    ev = cap + c["deuda"] - c["efectivo"]
    return {"capitalizacion": cap, "valor_empresa": ev,
            "precio_ventas": _cociente(cap, c["ventas"]), "valor_empresa_ventas": _cociente(ev, c["ventas"]),
            "precio_utilidad": _cociente(cap, c["utilidad_neta"]), "precio_flujo_libre": _cociente(cap, c["flujo_libre"]),
            "precio_libros": _cociente(cap, c["capital"])}


def capitalizacion_futura(ventas, crecimiento, margen_neto, per, anios):
    """Valor de mercado dentro de `anios` si las ventas crecen y el mercado paga `per` veces la utilidad."""
    return ventas * (1 + crecimiento) ** anios * margen_neto * per


def escenario(cap_actual, ventas, crecimiento, margen_neto, per, tasa, anios):
    """Resultado de un conjunto de supuestos: valor de hoy frente a la capitalización actual."""
    futura = capitalizacion_futura(ventas, crecimiento, margen_neto, per, anios)
    hoy = futura / (1 + tasa) ** anios
    return {"capitalizacion_futura": futura, "valor_hoy": hoy, "frente_a_cotizacion": hoy / cap_actual - 1,
            "rendimiento_anual": (futura / cap_actual) ** (1 / anios) - 1 if futura > 0 else float("nan")}


def crecimiento_requerido(cap_actual, ventas, margen_neto, per, tasa, anios):
    """Crecimiento anual de ventas que iguala el valor de hoy con la cotización (solución exacta)."""
    if min(cap_actual, ventas, margen_neto, per) <= 0:
        return float("nan")
    return (cap_actual * (1 + tasa) ** anios / (ventas * margen_neto * per)) ** (1 / anios) - 1


def historia_anual(estados):
    """Ventas, crecimiento y margen neto por año completo, para dar contexto a los supuestos."""
    df = estados.copy()
    df["anio"] = df["fecha_fin"].astype(str).str[:4].astype(int)
    anual = df.groupby("anio").filter(lambda g: len(g) == 4).groupby("anio")[["ingresos_totales", "utilidad_neta"]].sum()
    anual["crecimiento"] = anual["ingresos_totales"].pct_change()
    anual["margen_neto"] = anual["utilidad_neta"] / anual["ingresos_totales"]
    return anual.reset_index()
