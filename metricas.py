"""Cálculo de las métricas de Tesla (bloques 1, 2, 3 y 5) y de los hallazgos automáticos.

Lo usan la app (app.py) y las pruebas (tests/). Las definiciones de cada métrica
están en docs/diccionario_metricas.md.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

FLUJOS = [
    "ingresos_totales", "costo_ventas", "gastos_id", "gastos_venta_admin",
    "utilidad_operativa", "gastos_intereses", "utilidad_neta", "depreciacion",
    "flujo_operativo", "capex", "compensacion_acciones",
]
SALDOS = [
    "efectivo_e_inversiones", "cuentas_por_cobrar", "inventarios", "activo_circulante",
    "activo_total", "pasivo_circulante", "deuda_total", "pasivo_total", "capital_contable",
]
COLUMNAS_CAJA_CON_RAZON = ["margen_fcf", "conversion_caja", "capex_ingresos", "id_ingresos", "sbc_ingresos"]

# Umbrales de los hallazgos (ver docs/diccionario_metricas.md, sección 8)
UMBRAL_H1_PP = 0.5   # caída mínima del margen operativo (puntos porcentuales)
UMBRAL_H3_PP = 1.0   # cambio mínimo del ROE (puntos porcentuales)
UMBRAL_H4_PP = 1.0   # aumento mínimo de capex / ingresos (puntos porcentuales)


def cargar_datos(ruta):
    """Lee el CSV trimestral y lo deja indexado por fecha de cierre."""
    df = pd.read_csv(ruta, parse_dates=["fecha_fin"])
    df = df.sort_values("fecha_fin").set_index("fecha_fin")
    if not df.index.is_unique:
        raise ValueError("El CSV tiene trimestres duplicados")
    return df


def crecimiento_pct(serie, trimestres):
    """Variación frente a hace `trimestres`; vacía si la base no es positiva."""
    anterior = serie.shift(trimestres)
    return (serie / anterior - 1).where(anterior > 0)


def rentabilidad(f):
    """Bloque 2. `f` puede ser la tabla trimestral o la de últimos 12 meses (TTM)."""
    return pd.DataFrame({
        "margen_bruto": (f["ingresos_totales"] - f["costo_ventas"]) / f["ingresos_totales"],
        "margen_operativo": f["utilidad_operativa"] / f["ingresos_totales"],
        "margen_ebitda": (f["utilidad_operativa"] + f["depreciacion"]) / f["ingresos_totales"],
        "margen_neto": f["utilidad_neta"] / f["ingresos_totales"],
        "gasto_vya_pct_ingresos": f["gastos_venta_admin"] / f["ingresos_totales"],
    })


def caja_reinversion(f):
    """Bloque 5. `f` puede ser la tabla trimestral o la de últimos 12 meses (TTM)."""
    fcf = f["flujo_operativo"] - f["capex"]
    return pd.DataFrame({
        "feo": f["flujo_operativo"],
        "capex": f["capex"],
        "fcf": fcf,
        "margen_fcf": fcf / f["ingresos_totales"],
        "conversion_caja": (f["flujo_operativo"] / f["utilidad_neta"]).where(f["utilidad_neta"] > 0),
        "capex_ingresos": f["capex"] / f["ingresos_totales"],
        "id_ingresos": f["gastos_id"] / f["ingresos_totales"],
        "sbc_ingresos": f["compensacion_acciones"] / f["ingresos_totales"],
    })


@dataclass
class Metricas:
    """Todas las tablas calculadas a partir del CSV."""
    df: pd.DataFrame
    ttm: pd.DataFrame
    promedio: pd.DataFrame
    crecimiento: pd.DataFrame
    rent_trim: pd.DataFrame
    rent_ttm: pd.DataFrame
    eficiencia: pd.DataFrame
    caja_trim: pd.DataFrame
    caja_ttm: pd.DataFrame


def calcular(df):
    """Construye TTM, saldos promedio y las métricas de los cuatro bloques."""
    ttm = df[FLUJOS].rolling(4).sum()
    promedio = (df[SALDOS] + df[SALDOS].shift(4)) / 2

    crecimiento = pd.DataFrame({
        "ingresos_yoy": crecimiento_pct(df["ingresos_totales"], 4),
        "ingresos_qoq": crecimiento_pct(df["ingresos_totales"], 1),
        "utilidad_operativa_yoy": crecimiento_pct(df["utilidad_operativa"], 4),
    })
    rent_trim = rentabilidad(df)
    rent_ttm = rentabilidad(ttm)

    eficiencia = pd.DataFrame({
        "rotacion_activos": ttm["ingresos_totales"] / promedio["activo_total"],
        "rotacion_inventarios": ttm["costo_ventas"] / promedio["inventarios"],
        "rotacion_cxc": ttm["ingresos_totales"] / promedio["cuentas_por_cobrar"],
        "roa": ttm["utilidad_neta"] / promedio["activo_total"],
        "multiplicador_capital": promedio["activo_total"] / promedio["capital_contable"],
        "roe": ttm["utilidad_neta"] / promedio["capital_contable"],
    })
    eficiencia["dias_inventario"] = 365 / eficiencia["rotacion_inventarios"]
    eficiencia["dias_cobro"] = 365 / eficiencia["rotacion_cxc"]

    return Metricas(
        df=df, ttm=ttm, promedio=promedio, crecimiento=crecimiento,
        rent_trim=rent_trim, rent_ttm=rent_ttm, eficiencia=eficiencia,
        caja_trim=caja_reinversion(df), caja_ttm=caja_reinversion(ttm),
    )


def tabla_metricas(m, usar_ttm=True):
    """Una sola tabla con las razones de los cuatro bloques (para histograma y dispersión).

    Crecimiento y eficiencia son siempre las mismas; rentabilidad y caja cambian
    entre trimestral y últimos 12 meses según `usar_ttm`.
    """
    rentabilidad_ = m.rent_ttm if usar_ttm else m.rent_trim
    caja = m.caja_ttm if usar_ttm else m.caja_trim
    return pd.concat([m.crecimiento, rentabilidad_, m.eficiencia, caja[COLUMNAS_CAJA_CON_RAZON]], axis=1)


def cagr_ingresos(m):
    """CAGR de ingresos entre el primer y el último año completo: (CAGR, año inicial, año final)."""
    anual = m.ttm[m.ttm.index.month == 12].copy()
    anual.index = anual.index.year
    ingresos = anual["ingresos_totales"].dropna()
    anios = ingresos.index[-1] - ingresos.index[0]
    cagr = (ingresos.iloc[-1] / ingresos.iloc[0]) ** (1 / anios) - 1
    return cagr, int(ingresos.index[0]), int(ingresos.index[-1])


def hallazgos(m, fecha):
    """Lista de (código, frase) para un trimestre, comparando TTM contra hace cuatro trimestres."""
    posicion = m.df.index.get_loc(fecha)
    if posicion < 4:
        return []
    previa = m.df.index[posicion - 4]
    encontrados = []

    # H1: ingresos suben y el margen operativo baja
    crecimiento_ttm = m.ttm.loc[fecha, "ingresos_totales"] / m.ttm.loc[previa, "ingresos_totales"] - 1
    cambio_margen = (m.rent_ttm.loc[fecha, "margen_operativo"] - m.rent_ttm.loc[previa, "margen_operativo"]) * 100
    if crecimiento_ttm > 0 and cambio_margen <= -UMBRAL_H1_PP:
        encontrados.append(("H1", (
            f"Los ingresos de los últimos 12 meses crecieron {crecimiento_ttm:.1%}, pero el margen "
            f"operativo bajó {abs(cambio_margen):.1f} puntos "
            f"(de {m.rent_ttm.loc[previa, 'margen_operativo']:.1%} a {m.rent_ttm.loc[fecha, 'margen_operativo']:.1%}).")))

    # H2: la utilidad neta no se convierte en caja
    conversion = m.caja_ttm.loc[fecha, "conversion_caja"]
    if conversion < 1:
        encontrados.append(("H2", (
            f"Por cada dólar de utilidad neta (12 meses), el flujo operativo fue de {conversion:.2f} dólares.")))

    # H3: cambio del ROE explicado por DuPont
    roe_ahora, roe_antes = m.eficiencia.loc[fecha, "roe"], m.eficiencia.loc[previa, "roe"]
    if roe_ahora > 0 and roe_antes > 0 and abs(roe_ahora - roe_antes) * 100 >= UMBRAL_H3_PP:
        componentes = {
            "el margen neto": np.log(
                m.rent_ttm.loc[fecha, "margen_neto"] / m.rent_ttm.loc[previa, "margen_neto"]),
            "la rotación de activos": np.log(
                m.eficiencia.loc[fecha, "rotacion_activos"] / m.eficiencia.loc[previa, "rotacion_activos"]),
            "el apalancamiento (multiplicador de capital)": np.log(
                m.eficiencia.loc[fecha, "multiplicador_capital"] / m.eficiencia.loc[previa, "multiplicador_capital"]),
        }
        dominante = max(componentes, key=lambda nombre: abs(componentes[nombre]))
        encontrados.append(("H3", (
            f"El ROE pasó de {roe_antes:.1%} a {roe_ahora:.1%} (12 meses); el cambio se explica "
            f"principalmente por {dominante}.")))

    # H4: sube la intensidad de capital
    capex_ahora = m.caja_ttm.loc[fecha, "capex_ingresos"]
    capex_antes = m.caja_ttm.loc[previa, "capex_ingresos"]
    if (capex_ahora - capex_antes) * 100 >= UMBRAL_H4_PP:
        encontrados.append(("H4", (
            f"La inversión en capacidad (capex) pasó de {capex_antes:.1%} a {capex_ahora:.1%} de los ingresos.")))

    return encontrados


def calibracion(m):
    """Cuántos trimestres de la historia dispara cada regla (sirve para revisar umbrales)."""
    fechas = m.ttm["ingresos_totales"].dropna().index
    codigos = [c for fecha in fechas for c, _ in hallazgos(m, fecha)]
    return pd.Series(codigos, dtype=str).value_counts().reindex(["H1", "H2", "H3", "H4"], fill_value=0)


# ---------------------------------------------------------------- etapas de la historia
# Etapas propuestas para ordenar la lectura de los datos (inicio, fin, nombre, idea central).
ETAPAS = [
    ("2010-01-01", "2012-12-31", "1. Probar la idea",
     "Salida a bolsa, Roadster y primeras ventas; el negocio todavía consume caja."),
    ("2013-01-01", "2016-12-31", "2. Del lujo al volumen",
     "Model S y Model X; la empresa invierte en fábricas y baterías."),
    ("2017-01-01", "2019-12-31", "3. Producción masiva",
     "Model 3 y su rampa de producción: crecer sin quedarse sin efectivo."),
    ("2020-01-01", "2023-12-31", "4. Escala global",
     "Nuevas fábricas, más volumen y los márgenes más altos de su historia."),
    ("2024-01-01", "2026-12-31", "5. Presión y apuestas nuevas",
     "Menos crecimiento y márgenes a la baja; inversión en autonomía, robots y energía."),
]


def etapa_de(fecha):
    """Nombre de la etapa a la que pertenece una fecha de cierre."""
    for inicio, fin, nombre, _ in ETAPAS:
        if pd.Timestamp(inicio) <= fecha <= pd.Timestamp(fin):
            return nombre
    return "Sin etapa"


def financiamiento(m):
    """Cómo se pagó el crecimiento: flujo operativo, capex, flujo libre y acumulados."""
    d = m.df
    tabla = pd.DataFrame({
        "feo_ttm": m.ttm["flujo_operativo"],
        "capex_ttm": m.ttm["capex"],
        "fcf_ttm": m.ttm["flujo_operativo"] - m.ttm["capex"],
        "feo_acum": d["flujo_operativo"].cumsum(),
        "capex_acum": d["capex"].cumsum(),
    })
    tabla["fcf_acum"] = tabla["feo_acum"] - tabla["capex_acum"]
    tabla["cobertura_capex_ttm"] = tabla["feo_ttm"] / tabla["capex_ttm"]
    return tabla


def resumen_por_etapa(m):
    """Suma por etapa de ingresos, flujo operativo, capex y flujo libre, y cuánto del capex cubrió la operación.

    La cobertura queda vacía cuando la operación consumió caja (flujo operativo no positivo).
    """
    d = m.df.copy()
    d["etapa"] = [etapa_de(f) for f in d.index]
    tabla = d.groupby("etapa")[["ingresos_totales", "flujo_operativo", "capex", "utilidad_neta"]].sum(min_count=1)
    tabla["flujo_libre"] = tabla["flujo_operativo"] - tabla["capex"]
    tabla["cobertura_capex"] = (tabla["flujo_operativo"] / tabla["capex"]).where(tabla["flujo_operativo"] > 0)
    return tabla


def escala(m):
    """Ingresos de 12 meses frente a márgenes y gastos por dólar vendido (economías de escala)."""
    return pd.DataFrame({
        "ingresos_ttm": m.ttm["ingresos_totales"],
        "margen_bruto": m.rent_ttm["margen_bruto"],
        "margen_operativo": m.rent_ttm["margen_operativo"],
        "gasto_vya_pct_ingresos": m.rent_ttm["gasto_vya_pct_ingresos"],
        "id_ingresos": m.caja_ttm["id_ingresos"],
        "rotacion_activos": m.eficiencia["rotacion_activos"],
    }).dropna(subset=["ingresos_ttm"])
