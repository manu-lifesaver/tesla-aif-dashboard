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


def financiamiento(m, inicio=None, fin=None):
    """Cómo se pagó el crecimiento: flujo operativo, capex, flujo libre y acumulados.

    Los acumulados parten del primer trimestre del periodo elegido (por defecto, todo el historial).
    """
    d = m.df.loc[inicio:fin]
    tabla = pd.DataFrame({
        "feo_ttm": m.ttm["flujo_operativo"],
        "capex_ttm": m.ttm["capex"],
        "fcf_ttm": m.ttm["flujo_operativo"] - m.ttm["capex"],
        "feo_acum": d["flujo_operativo"].cumsum(),
        "capex_acum": d["capex"].cumsum(),
    }).loc[inicio:fin]
    tabla["fcf_acum"] = tabla["feo_acum"] - tabla["capex_acum"]
    tabla["cobertura_capex_ttm"] = tabla["feo_ttm"] / tabla["capex_ttm"]
    return tabla


def resumen_por_etapa(m, inicio=None, fin=None):
    """Suma por etapa (dentro del periodo elegido) de ingresos, flujo operativo, capex y flujo libre, y cuánto del capex cubrió la operación.

    La cobertura queda vacía cuando la operación consumió caja (flujo operativo no positivo).
    """
    d = m.df.loc[inicio:fin].copy()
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


# ---------------------------------------------------------------- reglas de los hallazgos
REGLAS = [
    ("H1", "Las ventas crecen, pero el margen operativo baja",
     f"Ingresos de 12 meses > 0% y margen operativo con una caída de al menos {UMBRAL_H1_PP} puntos frente a hace 4 trimestres."),
    ("H2", "La ganancia no se convierte en efectivo",
     "Flujo operativo / utilidad neta (12 meses) menor que 1, solo con utilidad neta positiva."),
    ("H3", "El rendimiento para el accionista (ROE) cambió mucho",
     f"El ROE cambia al menos {UMBRAL_H3_PP} punto frente a hace 4 trimestres; se atribuye al factor DuPont con mayor cambio."),
    ("H4", "Se está invirtiendo mucho más en capacidad",
     f"Capex / ingresos (12 meses) sube al menos {UMBRAL_H4_PP} punto frente a hace 4 trimestres."),
]


# ---------------------------------------------------------------- capítulo 4: análisis financieros
def vertical_resultados(m):
    """Estado de resultados como porcentaje de los ingresos (12 meses)."""
    ingresos = m.ttm["ingresos_totales"]
    tabla = pd.DataFrame({
        "Costo de ventas": m.ttm["costo_ventas"] / ingresos,
        "Investigación y desarrollo": m.ttm["gastos_id"] / ingresos,
        "Ventas y administración": m.ttm["gastos_venta_admin"] / ingresos,
        "Utilidad operativa": m.ttm["utilidad_operativa"] / ingresos,
    })
    tabla["Otros conceptos"] = 1 - tabla.sum(axis=1, skipna=False)
    return tabla.dropna()


def vertical_balance(m):
    """Composición del activo y de su financiamiento como porcentaje del activo total."""
    d = m.df
    activo = d["activo_total"]
    resultado = pd.DataFrame({
        "Efectivo e inversiones": d["efectivo_e_inversiones"] / activo,
        "Cuentas por cobrar": d["cuentas_por_cobrar"] / activo,
        "Inventarios": d["inventarios"] / activo,
        "Otros activos circulantes": (d["activo_circulante"] - d["efectivo_e_inversiones"]
                                      - d["cuentas_por_cobrar"] - d["inventarios"]) / activo,
        "Activos de largo plazo": (activo - d["activo_circulante"]) / activo,
    }).dropna()
    financiamiento_ = pd.DataFrame({
        "Pasivo de corto plazo": d["pasivo_circulante"] / activo,
        "Pasivo de largo plazo": (d["pasivo_total"] - d["pasivo_circulante"]) / activo,
        "Capital contable": d["capital_contable"] / activo,
        "Participaciones redimibles y otros": (activo - d["pasivo_total"] - d["capital_contable"]) / activo,
    }).dropna()
    return resultado, financiamiento_


def indice_base(m, anio):
    """Series anuales (cierre de diciembre) en índice con base 100 en `anio`."""
    cierre = m.df[m.df.index.month == 12]
    ttm = m.ttm[m.ttm.index.month == 12]
    series = pd.DataFrame({
        "Ventas": ttm["ingresos_totales"],
        "Activo total": cierre["activo_total"],
        "Capital contable": cierre["capital_contable"],
        "Inventarios": cierre["inventarios"],
        "Cuentas por cobrar": cierre["cuentas_por_cobrar"],
    })
    series.index = series.index.year
    if anio not in series.index:
        return series.iloc[0:0]
    base = series.loc[anio]
    indice = series.loc[anio:] / base.where(base > 0) * 100
    return indice.dropna(how="all")


def liquidez_y_deuda(m):
    """Razones de liquidez y de apalancamiento por trimestre."""
    d = m.df
    deuda_cobertura = (m.ttm["utilidad_operativa"] / m.ttm["gastos_intereses"]).where(m.ttm["gastos_intereses"] > 0)
    return pd.DataFrame({
        "razon_circulante": d["activo_circulante"] / d["pasivo_circulante"],
        "prueba_acida": (d["activo_circulante"] - d["inventarios"]) / d["pasivo_circulante"],
        "efectivo_sobre_pasivo_corto": d["efectivo_e_inversiones"] / d["pasivo_circulante"],
        "pasivo_sobre_activo": d["pasivo_total"] / d["activo_total"],
        "deuda_sobre_capital": (d["deuda_total"] / d["capital_contable"]).where(d["capital_contable"] > 0),
        "deuda_neta": d["deuda_total"] - d["efectivo_e_inversiones"],
        "cobertura_intereses": deuda_cobertura,
    })


def capital_de_trabajo(m):
    """Capital de trabajo y ciclo operativo (días de inventario + días de cobro)."""
    d = m.df
    tabla = pd.DataFrame({
        "capital_trabajo": d["activo_circulante"] - d["pasivo_circulante"],
        "dias_inventario": m.eficiencia["dias_inventario"],
        "dias_cobro": m.eficiencia["dias_cobro"],
    })
    tabla["ciclo_operativo"] = tabla["dias_inventario"] + tabla["dias_cobro"]
    return tabla


def dupont_atribucion(m, fecha_ini, fecha_fin):
    """Cuánto del cambio del ROE entre dos fechas aporta cada factor (reparto proporcional a los logaritmos)."""
    factores = pd.DataFrame({
        "Margen neto": m.rent_ttm["margen_neto"],
        "Rotación de activos": m.eficiencia["rotacion_activos"],
        "Multiplicador de capital": m.eficiencia["multiplicador_capital"],
    })
    roe = m.eficiencia["roe"]
    if pd.isna(roe.get(fecha_ini)) or pd.isna(roe.get(fecha_fin)) or roe[fecha_ini] <= 0 or roe[fecha_fin] <= 0:
        return None
    logs = np.log(factores.loc[fecha_fin] / factores.loc[fecha_ini])
    cambio = roe[fecha_fin] - roe[fecha_ini]
    if logs.abs().sum() == 0:
        return None
    aporte = logs / logs.sum() * cambio if logs.sum() != 0 else logs * 0
    return {"roe_ini": roe[fecha_ini], "roe_fin": roe[fecha_fin], "cambio": cambio,
            "factores_ini": factores.loc[fecha_ini], "factores_fin": factores.loc[fecha_fin], "aporte": aporte}
