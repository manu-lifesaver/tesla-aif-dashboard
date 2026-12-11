"""Descarga los datos de Tesla desde la SEC y construye el CSV trimestral.

Uso:
    python actualizar_datos.py                  # descarga y reconstruye el CSV
    python actualizar_datos.py --sin-descarga   # reconstruye con el JSON local
"""
import argparse
import json
import os
from functools import lru_cache
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

CIK = "0001318605"  # Tesla, Inc.
URL = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json"
RAIZ = Path(__file__).parent
SALIDA = RAIZ / "data" / "raw" / "tesla_companyfacts.json"
CSV = RAIZ / "data" / "estados_financieros_trimestrales.csv"

FORMULARIOS = ["10-Q", "10-K", "10-Q/A", "10-K/A"]
FINES_TRIMESTRE = [(3, 31), (6, 30), (9, 30), (12, 31)]
MILLON = 1e6

COLUMNAS = [
    "periodo", "fecha_fin", "origen",
    "ingresos_totales", "costo_ventas", "gastos_id", "gastos_venta_admin",
    "utilidad_operativa", "gastos_intereses", "utilidad_neta", "depreciacion",
    "efectivo_e_inversiones", "cuentas_por_cobrar", "inventarios",
    "activo_circulante", "activo_total", "pasivo_circulante", "deuda_total",
    "pasivo_total", "capital_contable",
    "flujo_operativo", "capex", "compensacion_acciones",
    "ingresos_automotriz", "ingresos_energia", "ingresos_servicios_otros",
]
COLUMNAS_SEGMENTO = ["ingresos_automotriz", "ingresos_energia", "ingresos_servicios_otros"]


# ---------------------------------------------------------------- descarga
def descargar_crudo():
    """Baja el JSON completo de hechos financieros y lo guarda en data/raw/."""
    load_dotenv()
    user_agent = os.getenv("SEC_USER_AGENT")
    if not user_agent:
        raise SystemExit("Falta SEC_USER_AGENT en el archivo .env")

    respuesta = requests.get(URL, headers={"User-Agent": user_agent}, timeout=30)
    respuesta.raise_for_status()

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(respuesta.json()), encoding="utf-8")
    _datos.cache_clear()
    tamano_mb = SALIDA.stat().st_size / 1e6
    print(f"Guardado: {SALIDA.relative_to(RAIZ)} ({tamano_mb:.1f} MB)")


# ------------------------------------------------------------- extraccion
@lru_cache(maxsize=1)
def _datos():
    return json.loads(SALIDA.read_text(encoding="utf-8"))


def _cargar_hechos(etiqueta):
    """Filas de una etiqueta us-gaap, con la versión más reciente de cada periodo."""
    filas = _datos()["facts"]["us-gaap"][etiqueta]["units"]["USD"]
    df = pd.DataFrame(filas)
    df = df[df["form"].isin(FORMULARIOS)]
    claves = ["start", "end"] if "start" in df.columns else ["end"]
    df = df.sort_values("filed").drop_duplicates(subset=claves, keep="last")
    df["fin"] = pd.to_datetime(df["end"])
    return df


def serie_trimestral_flujo(etiqueta):
    """Serie trimestral de una partida de flujo (resultados o caja).

    Usa el trimestre reportado directamente cuando existe. Si no (el Q4,
    que el 10-K solo da como año completo), lo obtiene restando acumulados.
    """
    df = _cargar_hechos(etiqueta)
    df["inicio"] = pd.to_datetime(df["start"])
    df["dias"] = (df["fin"] - df["inicio"]).dt.days

    directos = df[df["dias"].between(80, 100)].set_index("fin")["val"].to_dict()

    desde_enero = df[
        (df["inicio"].dt.month == 1) & (df["inicio"].dt.day == 1) & (df["dias"] >= 80)
    ]
    acumulados = desde_enero.set_index("fin")["val"].to_dict()

    resultado = {}
    for anio in range(int(df["fin"].dt.year.min()), int(df["fin"].dt.year.max()) + 1):
        previo = 0
        for mes, dia in FINES_TRIMESTRE:
            fin = pd.Timestamp(anio, mes, dia)
            if fin in directos:
                resultado[fin] = directos[fin]
            elif fin in acumulados and previo is not None:
                resultado[fin] = acumulados[fin] - previo
            previo = acumulados.get(fin)
    return pd.Series(resultado, name=etiqueta, dtype=float).sort_index()


def serie_anual_flujo(etiqueta):
    """Total del año completo (cierre a 31 de diciembre) de una partida de flujo."""
    df = _cargar_hechos(etiqueta)
    df["inicio"] = pd.to_datetime(df["start"])
    df["dias"] = (df["fin"] - df["inicio"]).dt.days
    anual = df[(df["dias"] >= 355) & (df["fin"].dt.month == 12) & (df["fin"].dt.day == 31)]
    return anual.set_index("fin")["val"].sort_index()


def _presentacion_de_referencia():
    """Para cada fecha de cierre, el reporte (accn) más reciente que presenta el activo."""
    filas = _datos()["facts"]["us-gaap"]["Assets"]["units"]["USD"]
    df = pd.DataFrame(filas)
    df = df[df["form"].isin(FORMULARIOS)]
    df = df.sort_values("filed").drop_duplicates(subset=["end"], keep="last")
    return df.set_index("end")["accn"].to_dict()


def serie_balance(etiqueta):
    """Serie de una partida de balance (saldo a fecha de cierre).

    Todas las partidas de una misma fecha se toman del mismo reporte (el que
    presenta el activo), para no mezclar cifras originales con reexpresadas.
    Si la partida no aparece en ese reporte, se usa su versión más reciente.
    """
    filas = _datos()["facts"]["us-gaap"][etiqueta]["units"]["USD"]
    df = pd.DataFrame(filas)
    df = df[df["form"].isin(FORMULARIOS)]
    referencia = _presentacion_de_referencia()
    df["preferida"] = df["accn"] == df["end"].map(referencia)
    df = df.sort_values(["end", "preferida", "filed"]).drop_duplicates(subset=["end"], keep="last")
    df["fin"] = pd.to_datetime(df["end"])
    return df.set_index("fin")["val"].sort_index().rename(etiqueta)


def _vacia():
    return pd.Series(dtype=float, index=pd.DatetimeIndex([]))


def _flujo(etiqueta):
    try:
        return serie_trimestral_flujo(etiqueta)
    except KeyError:
        return _vacia()


def _balance(etiqueta):
    try:
        return serie_balance(etiqueta).astype(float)
    except KeyError:
        return _vacia()


def _fines_trimestre(desde, hasta):
    fines = []
    for anio in range(desde.year, hasta.year + 1):
        for mes, dia in FINES_TRIMESTRE:
            fin = pd.Timestamp(anio, mes, dia)
            if desde <= fin <= hasta:
                fines.append(fin)
    return pd.DatetimeIndex(fines)


# ------------------------------------------------------------ construccion
def _deuda_total():
    """Deuda total (incluye arrendamientos financieros), ensamblada por etapas.

    Tesla cambió de etiquetas con los años. Cada etapa cuadra con el balance.
    """
    etapa_a = (
        _balance("LongTermDebtCurrent") + _balance("LongTermDebtNoncurrent")
        + _balance("CapitalLeaseObligationsCurrent") + _balance("CapitalLeaseObligationsNoncurrent")
    )
    etapa_b = (
        _balance("LongTermDebtAndCapitalLeaseObligations")
        + _balance("LongTermDebtAndCapitalLeaseObligationsCurrent")
    )
    etapa_c = (
        _balance("LongTermDebt") + _balance("DebtCurrent")
        + _balance("FinanceLeaseLiabilityCurrent") + _balance("FinanceLeaseLiabilityNoncurrent")
    )
    return pd.concat([
        etapa_a[etapa_a.index <= "2014-09-30"],
        etapa_b[(etapa_b.index >= "2014-12-31") & (etapa_b.index <= "2018-12-31")],
        etapa_c[etapa_c.index >= "2019-03-31"],
    ])


def construir_tabla():
    """Devuelve (tabla en millones de USD indexada por fecha, series auxiliares)."""
    efectivo = _balance("CashAndCashEquivalentsAtCarryingValue")
    inversiones = _balance("ShortTermInvestments")

    capital_matriz = _balance("StockholdersEquity")
    participacion_no_controladora = _balance("MinorityInterest")
    capital_total = _balance(
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    ).combine_first(
        capital_matriz + participacion_no_controladora.reindex(capital_matriz.index).fillna(0))

    columnas = {
        # Resultados
        "ingresos_totales": _flujo("Revenues").combine_first(
            _flujo("RevenueFromContractWithCustomerExcludingAssessedTax")),
        "costo_ventas": _flujo("CostOfRevenue"),
        "gastos_id": _flujo("ResearchAndDevelopmentExpense"),
        "gastos_venta_admin": _flujo("SellingGeneralAndAdministrativeExpense"),
        "utilidad_operativa": _flujo("OperatingIncomeLoss"),
        "gastos_intereses": _flujo("InterestExpense").combine_first(
            _flujo("InterestExpenseNonoperating")),
        "utilidad_neta": _flujo("NetIncomeLoss"),
        "depreciacion": _flujo("Depreciation").combine_first(
            _flujo("DepreciationDepletionAndAmortization")),
        # Balance
        "efectivo_e_inversiones": efectivo + inversiones.reindex(efectivo.index).fillna(0),
        "cuentas_por_cobrar": _balance("AccountsReceivableNetCurrent"),
        "inventarios": _balance("InventoryNet"),
        "activo_circulante": _balance("AssetsCurrent"),
        "activo_total": _balance("Assets"),
        "pasivo_circulante": _balance("LiabilitiesCurrent"),
        "deuda_total": _deuda_total(),
        "pasivo_total": _balance("Liabilities"),
        "capital_contable": _balance("StockholdersEquity"),
        # Flujo
        "flujo_operativo": _flujo("NetCashProvidedByUsedInOperatingActivities").combine_first(
            _flujo("NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")),
        "capex": _flujo("PaymentsToAcquirePropertyPlantAndEquipment"),
        "compensacion_acciones": _flujo("ShareBasedCompensation"),
    }
    auxiliares = {
        "utilidad_bruta": _flujo("GrossProfit"),
        "pasivo_y_capital": _balance("LiabilitiesAndStockholdersEquity"),
        "capital_total": capital_total,
        "redimible": _balance("RedeemableNoncontrollingInterestEquityCarryingAmount"),
        "temporal_matriz": _balance("TemporaryEquityCarryingAmountAttributableToParent"),
    }

    tabla = pd.DataFrame(columnas)
    tabla = tabla[[(f.month, f.day) in FINES_TRIMESTRE for f in tabla.index]]
    tabla = tabla[tabla.index >= "2010-01-01"].dropna(how="all")

    fines = _fines_trimestre(tabla.index.min(), tabla.index.max())
    tabla = tabla.reindex(fines) / MILLON
    auxiliares = {k: v.reindex(fines) / MILLON for k, v in auxiliares.items()}
    return tabla, auxiliares


def tabla_para_csv(tabla):
    """Añade identificación y segmentos vacíos, y ordena las columnas."""
    salida = tabla.reset_index(names="fecha_fin")
    anio = salida["fecha_fin"].dt.year.astype(str)
    trimestre = ((salida["fecha_fin"].dt.month - 1) // 3 + 1).astype(str)
    salida["periodo"] = anio + "-Q" + trimestre
    salida["origen"] = salida["fecha_fin"].dt.month.map(
        lambda mes: "derivado" if mes == 12 else "10-Q")
    salida["fecha_fin"] = salida["fecha_fin"].dt.strftime("%Y-%m-%d")
    for columna in COLUMNAS_SEGMENTO:
        salida[columna] = float("nan")  # no disponible en companyfacts (v3)
    return salida[COLUMNAS]


# ------------------------------------------------------------- validacion
def validar(tabla, auxiliares):
    """Aplica las validaciones del diseño de datos. Devuelve la lista de problemas."""
    problemas = []

    def revisar(nombre, diferencia, tolerancia):
        for fecha, valor in diferencia[diferencia.abs() > tolerancia].items():
            problemas.append(f"{nombre}: {fecha:%Y-%m-%d} (diferencia {valor:,.1f})")

    revisar("Activo != Pasivo y capital (total reportado)",
            tabla["activo_total"] - auxiliares["pasivo_y_capital"], 0.5)

    suma = (tabla["pasivo_total"] + auxiliares["capital_total"]
            + auxiliares["redimible"].fillna(0) + auxiliares["temporal_matriz"].fillna(0))
    # Antes de 2015-12 no hay etiqueta para una partida de entre 46 y 78 millones
    # (limitación conocida); el total reportado sí cuadra (comprobación anterior).
    diferencia = (tabla["activo_total"] - suma)[tabla.index >= "2015-12-31"]
    revisar("Activo != Pasivo + Capital + redimible", diferencia, 1.5)

    revisar("Ingresos - Costo != Utilidad bruta",
            tabla["ingresos_totales"] - tabla["costo_ventas"] - auxiliares["utilidad_bruta"], 1.0)

    for etiqueta, columna in [
        ("Revenues", "ingresos_totales"),
        ("NetIncomeLoss", "utilidad_neta"),
        ("NetCashProvidedByUsedInOperatingActivities", "flujo_operativo"),
    ]:
        for fecha, total in (serie_anual_flujo(etiqueta) / MILLON).items():
            del_anio = tabla[columna][tabla.index.year == fecha.year]
            if len(del_anio) == 4 and del_anio.notna().all():
                if abs(del_anio.sum() - total) > 1.0:
                    problemas.append(
                        f"Suma de trimestres != año ({columna}): {fecha.year} "
                        f"(diferencia {del_anio.sum() - total:,.1f})")

    vacios = tabla.index[tabla.isna().all(axis=1)]
    for fecha in vacios:
        problemas.append(f"Trimestre sin ningún dato: {fecha:%Y-%m-%d}")
    return problemas


def reporte_cobertura(tabla):
    """Muestra desde cuándo hay datos en cada columna y dónde están los huecos."""
    print("\nCOBERTURA (primer trimestre con dato, huecos desde entonces)")
    for columna in tabla.columns:
        con_dato = tabla[columna].dropna()
        if con_dato.empty:
            print(f"  {columna:24} sin datos")
            continue
        desde = con_dato.index.min()
        resto = tabla.loc[desde:, columna]
        fechas = resto[resto.isna()].index
        detalle = ", ".join(f"{f:%Y-%m}" for f in fechas[:8])
        print(f"  {columna:24} desde {desde:%Y-%m-%d}  huecos: {len(fechas)} {detalle}")


# -------------------------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(description="Actualiza el CSV de Tesla desde la SEC.")
    parser.add_argument("--sin-descarga", action="store_true",
                        help="No descarga: reconstruye el CSV con el JSON ya guardado.")
    argumentos = parser.parse_args()

    if not argumentos.sin_descarga:
        descargar_crudo()

    tabla, auxiliares = construir_tabla()
    problemas = validar(tabla, auxiliares)
    reporte_cobertura(tabla)

    print(f"\nVALIDACIONES: {len(problemas)} problema(s)")
    for problema in problemas:
        print("  -", problema)

    CSV.parent.mkdir(parents=True, exist_ok=True)
    tabla_para_csv(tabla).to_csv(CSV, index=False, float_format="%.3f")
    print(f"\nCSV: {CSV.relative_to(RAIZ)} ({len(tabla)} trimestres, "
          f"{tabla.index.min():%Y-%m-%d} a {tabla.index.max():%Y-%m-%d})")


if __name__ == "__main__":
    main()