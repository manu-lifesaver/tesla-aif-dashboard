"""Texto narrativo de cada etapa de Tesla, escrito a partir de las cifras reales del periodo.

Los hechos (Roadster, Model 3, etc.) salen de `data/linea_de_tiempo.csv`; las cifras se calculan
aquí a partir de los estados financieros, de modo que el texto no se desactualiza si cambian los datos.
"""
import numpy as np
import pandas as pd

import metricas


def _usd(valor):
    """Millones de USD a texto legible: «6.8 mil millones de USD» o «467 millones de USD»."""
    if abs(valor) >= 1000:
        return f"{valor / 1000:,.1f} mil millones de USD"
    return f"{valor:,.0f} millones de USD"


def _mm(valor):
    """Versión corta sin la moneda, para segundas menciones."""
    return f"{valor / 1000:,.1f} mil M"


def _pct(valor):
    return f"{valor:.1%}"


def panorama(m, inicio, fin):
    """Cifras de una etapa completa: ventas de 12 meses, márgenes, acumulados, caja y deuda."""
    d = m.df.loc[inicio:fin]
    ultimo = d.index[-1]
    t = m.ttm
    margen = t["utilidad_operativa"] / t["ingresos_totales"]
    previos = m.df.index[m.df.index < pd.Timestamp(inicio)]
    base = t.loc[previos[-1], "ingresos_totales"] if len(previos) else np.nan
    margen_ini = margen.loc[previos[-1]] if len(previos) else np.nan
    ventas_fin = t.loc[ultimo, "ingresos_totales"]
    margen_etapa = margen.loc[inicio:fin].dropna()
    deuda = d["deuda_total"].dropna()
    deuda_previa = m.df.loc[previos, "deuda_total"].dropna() if len(previos) else pd.Series(dtype=float)
    flujo, capex = d["flujo_operativo"].sum(), d["capex"].sum()
    return {
        "periodo_fin": m.df.loc[ultimo, "periodo"],
        "ventas_acum": d["ingresos_totales"].sum(),
        "ventas_base": base,
        "ventas_fin": ventas_fin,
        "veces": ventas_fin / base if pd.notna(base) and base > 0 else np.nan,
        "margen_ini": margen_ini,
        "margen_max_previo": margen.loc[:pd.Timestamp(inicio) - pd.Timedelta(days=1)].max(),
        "margen_fin": margen.loc[ultimo],
        "margen_max": margen_etapa.max(),
        "periodo_margen_max": m.df.loc[margen_etapa.idxmax(), "periodo"] if len(margen_etapa) else "",
        "neta_acum": d["utilidad_neta"].sum(),
        "flujo_libre_acum": (d["flujo_operativo"] - d["capex"]).sum(),
        "cobertura": flujo / capex if flujo > 0 and capex > 0 else np.nan,
        "efectivo_fin": d["efectivo_e_inversiones"].iloc[-1],
        "deuda_ini": deuda_previa.iloc[-1] if len(deuda_previa) else (deuda.iloc[0] if len(deuda) else np.nan),
        "deuda_fin": deuda.iloc[-1] if len(deuda) else np.nan,
        "capex_ventas_fin": t.loc[ultimo, "capex"] / ventas_fin,
        "id_ventas_fin": t.loc[ultimo, "gastos_id"] / ventas_fin,
        "capex_ventas_ini": t.loc[previos[-1], "capex"] / t.loc[previos[-1], "ingresos_totales"] if len(previos) and pd.notna(base) else np.nan,
        "id_ventas_ini": t.loc[previos[-1], "gastos_id"] / t.loc[previos[-1], "ingresos_totales"] if len(previos) and pd.notna(base) else np.nan,
        "margen_bruto_fin": 1 - t.loc[ultimo, "costo_ventas"] / ventas_fin,
        "por_anio": d.groupby(d.index.year)[["flujo_operativo", "capex"]].sum(),
    }


def _etapa_1(p):
    historia = (
        "Tesla empezó vendiendo muy poco. Su primer coche, el Roadster, llegó a los clientes en 2008 y ese mismo año la "
        "empresa estuvo cerca de la quiebra: un bono convertible la sacó del apuro y en 2009 Daimler compró 10% del capital. "
        "En junio de 2010 salió a bolsa y en 2012 llegó el Model S, el primer modelo diseñado desde cero y la base de lo que vino después.")
    cifras = (
        f"En esta etapa Tesla vendió {_usd(p['ventas_acum'])} en total y perdió {_usd(-p['neta_acum'])} netos (los datos de 2010 y "
        f"principios de 2011 son parciales). Al cierre de 2012 gastaba casi dos dólares por cada dólar vendido: el margen operativo de "
        f"12 meses era de {_pct(p['margen_fin'])}, y solo la inversión en fábricas y equipo equivalía a {_pct(p['capex_ventas_fin'])} de las ventas. "
        f"El efectivo libre acumulado fue de {_usd(p['flujo_libre_acum'])}: la operación no alcanzaba para pagar lo que la empresa invertía, "
        "así que el crecimiento dependía de dinero externo (el bono, un socio industrial y la bolsa). Las cantidades son pequeñas, "
        "pero el negocio aún no había demostrado que podía sostenerse solo.")
    return historia, cifras


def _etapa_2(p):
    historia = (
        "Con el Model S en las calles y el Model X en camino, Tesla pasó del coche de lujo para pocos al intento de producir en volumen. "
        "En 2014 se sentaron las bases de la Gigafactory de baterías y en 2015 el Model S superó las 100 mil unidades, el eléctrico más "
        "vendido hasta entonces. Era una apuesta por adelantado: fábricas y baterías propias antes de tener las ventas que las justificaran.")
    cifras = (
        f"Las ventas de 12 meses pasaron de {_usd(p['ventas_base'])} a {_usd(p['ventas_fin'])}, multiplicadas por {p['veces']:.0f} en cuatro años. "
        f"El margen bruto llegó a {_pct(p['margen_bruto_fin'])}: ya se ganaba algo al fabricar, pero no alcanzaba para cubrir investigación, ventas y "
        f"administración, y el margen operativo seguía en {_pct(p['margen_fin'])}. El efectivo libre acumulado fue de {_usd(p['flujo_libre_acum'])}, "
        f"y la deuda total pasó de {_usd(p['deuda_ini'])} a {_usd(p['deuda_fin'])}. Lectura: crecer tan rápido costaba más de lo que la "
        "operación generaba, y la diferencia se cubrió con financiamiento.")
    return historia, cifras


def _etapa_3(p):
    a = p["por_anio"]
    historia = (
        "El Model 3, pensado para el mercado masivo, empezó a entregarse en julio de 2017 con un precio inicial de 35 mil dólares. A mediados de 2018 "
        "la producción sufrió el llamado «infierno de producción»: retrasos y cuellos de botella en una rampa que ponía a prueba a toda la empresa. "
        "Superado ese tramo, las ventas siguieron creciendo.")
    cifras = (
        f"Las ventas de 12 meses se multiplicaron por {p['veces']:.1f}, de {_mm(p['ventas_base'])} a {_mm(p['ventas_fin'])}, pero la etapa cerró con una pérdida "
        f"neta acumulada de {_usd(-p['neta_acum'])} y un efectivo libre de {_usd(p['flujo_libre_acum'])}. El cambio importante ocurrió dentro de la etapa: "
        f"en 2018 el efectivo de la operación ({_mm(a.loc[2018, 'flujo_operativo'])}) igualó la inversión en fábricas ({_mm(a.loc[2018, 'capex'])}) "
        f"y en 2019 la superó ({_mm(a.loc[2019, 'flujo_operativo'])} frente a {_mm(a.loc[2019, 'capex'])}). Al cierre de 2019 el margen operativo estaba "
        f"casi en equilibrio ({_pct(p['margen_fin'])}), con {_usd(p['deuda_fin'])} de deuda y {_usd(p['efectivo_fin'])} en caja. "
        "Lectura: el crecimiento empezó a pagarse con la propia operación, aunque con poca holgura.")
    return historia, cifras


def _etapa_4(p):
    historia = (
        "Con el Model 3 y el Model Y produciéndose a gran escala y con fábricas nuevas, Tesla entró en la etapa de mayor crecimiento y rentabilidad de su historia. "
        "Dejó de ser una empresa con pérdidas para ganar dinero cada año y generar más efectivo del que invertía.")
    cifras = (
        f"Las ventas de 12 meses pasaron de {_mm(p['ventas_base'])} a {_mm(p['ventas_fin'])} (multiplicadas por {p['veces']:.1f}) y la utilidad neta acumulada fue de "
        f"{_usd(p['neta_acum'])}. El margen operativo subió de {_pct(p['margen_ini'])} a un máximo de {_pct(p['margen_max'])} en {p['periodo_margen_max']}. "
        f"La operación cubrió {p['cobertura']:.2f} veces el capex: a diferencia de las etapas anteriores, la expansión se pagó con las propias ventas. "
        f"La deuda total bajó de {_mm(p['deuda_ini'])} a {_mm(p['deuda_fin'])} mientras el efectivo llegó a {_mm(p['efectivo_fin'])}. "
        f"Una señal de lo que vendría: al cierre de 2023 el margen operativo ya había caído a {_pct(p['margen_fin'])}; los datos no explican por qué.")
    return historia, cifras


def _etapa_5(p):
    historia = (
        "Desde 2024 el crecimiento se frena: en 2025 los ingresos bajaron por primera vez en un año completo (3%, hasta 94.8 mil millones de USD) y las "
        "entregas cayeron. A la vez, Tesla reorientó recursos: en enero de 2026 anunció el fin del Model S y el Model X para dar paso a Optimus, su robot "
        f"humanoide, y a la producción del Cybercab, un robotaxi. La etapa sigue en curso: las cifras llegan hasta {p['periodo_fin']}.")
    cifras = (
        f"Las ventas de 12 meses son de {_mm(p['ventas_fin'])}, solo {p['veces'] - 1:.0%} más que al cierre de 2023: el crecimiento exponencial quedó atrás. "
        f"El margen operativo bajó a {_pct(p['margen_fin'])} (su máximo anterior fue {_pct(p['margen_max_previo'])}), mientras que investigación y desarrollo subió de "
        f"{_pct(p['id_ventas_ini'])} a {_pct(p['id_ventas_fin'])} de las ventas y el capex de {_pct(p['capex_ventas_ini'])} a {_pct(p['capex_ventas_fin'])}. "
        "Tesla gasta más por cada dólar vendido en apuestas que todavía no tienen ingresos relevantes. "
        f"Aun así, la operación cubre {p['cobertura']:.2f} veces el capex, el efectivo es de {_mm(p['efectivo_fin'])} y la deuda de {_mm(p['deuda_fin'])}: "
        "hay margen para financiar las apuestas, pero la utilidad ya no crece al ritmo de las ventas.")
    return historia, cifras


TEXTOS = {"1. Probar la idea": _etapa_1, "2. Del lujo al volumen": _etapa_2, "3. Producción masiva": _etapa_3,
          "4. Escala global": _etapa_4, "5. Presión y apuestas nuevas": _etapa_5}


def narrativa(m, inicio, fin, nombre):
    """Devuelve (qué pasó, qué significan las cifras) de una etapa, calculado con todos sus datos."""
    return TEXTOS[nombre](panorama(m, inicio, fin))
