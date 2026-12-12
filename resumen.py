"""Cifras del resumen ejecutivo: se calculan con los mismos módulos que los capítulos, sin números escritos a mano."""
import metricas
import negocio
import mercado
import pares
import riesgos
import valuacion

SUPUESTOS = {"margen_neto": 0.10, "per": 30, "tasa": 0.10, "anios": 5}


def _pares(df_pares):
    """Puesto de Tesla en el último año con datos, para las razones donde hay al menos tres empresas."""
    if df_pares is None:
        return None
    d = pares.razones(df_pares)
    salida = {}
    for clave in ("margen_operativo", "margen_neto", "flujo_ventas"):
        anio = pares.ultimo_anio(d, clave)
        if anio is None:
            continue
        tabla = pares.posiciones(d, clave, anio)
        puesto = tabla.index[tabla["empresa"] == "Tesla"]
        if len(puesto):
            salida[clave] = {"anio": anio, "puesto": int(puesto[0]) + 1, "de": len(tabla),
                             "valor": float(tabla.loc[puesto[0], clave])}
    return salida or None


def _valuacion(estados, precio, acciones):
    """Múltiplos y exigencia implícita con los supuestos de referencia, o None si falta el precio o las acciones."""
    if precio is None or acciones is None or precio.empty:
        return None
    c = valuacion.cifras_sec(estados)
    mult = valuacion.multiplos(float(precio["cierre"].iloc[-1]), acciones["acciones_millones"], c)
    s = SUPUESTOS
    anual = valuacion.historia_anual(estados).iloc[-1]
    return {"fecha": precio["fecha"].iloc[-1], "precio": float(precio["cierre"].iloc[-1]), "mult": mult, "cifras": c,
            "requerido": valuacion.crecimiento_requerido(mult["capitalizacion"], c["ventas"], s["margen_neto"],
                                                         s["per"], s["tasa"], s["anios"]),
            "anio_ref": int(anual["anio"]), "crec_ref": float(anual["crecimiento"]), "margen_ref": float(anual["margen_neto"])}


def cifras(m, estados, precio=None, acciones=None, df_pares=None):
    """Todo lo que usa el resumen: historia, financiamiento, pares, riesgos, valuación y mercado."""
    cagr, anio_i, anio_f = metricas.cagr_ingresos(m)
    margen = m.rent_ttm["margen_operativo"].dropna()
    etapas = metricas.resumen_por_etapa(m)
    fin = metricas.financiamiento(m).iloc[-1]
    lista = riesgos.cargar_riesgos()["riesgos"]
    datos_mercado = mercado.cargar_mercado()
    nombres = {r["clave"]: r["nombre"] for r in negocio.cargar_negocio()["ramas"]}
    return {
        "periodo": m.df["periodo"].iloc[-1], "ventas_12m": float(m.ttm["ingresos_totales"].iloc[-1]),
        "cagr": float(cagr), "anio_i": anio_i, "anio_f": anio_f,
        "margen_max": float(margen.max()), "fecha_margen_max": margen.idxmax(), "margen_hoy": float(margen.iloc[-1]),
        "etapas": etapas, "fcf_acum": float(fin["fcf_acum"]), "feo_acum": float(fin["feo_acum"]),
        "capex_acum": float(fin["capex_acum"]),
        "fcf_12m": float(fin["fcf_ttm"]), "capex_12m": float(fin["capex_ttm"]),
        "pares": _pares(df_pares),
        "riesgos_top": lista[:3], "riesgos_presentes": sum(r["probabilidad"] == "Ya presente" for r in lista),
        "riesgos_total": len(lista),
        "valuacion": _valuacion(estados, precio, acciones),
        "cuotas": [(nombres[c["rama"]], mercado.porcentaje(c), c["anio"]) for c in datos_mercado["cuotas"]],
    }
