"""Descarga de la SEC los resultados anuales de los pares de Tesla y arma `data/pares_anuales.csv`.

Pares que reportan a la SEC con formulario 10-K: General Motors, Ford, Rivian y Lucid.
Tesla se toma de `data/estados_financieros_trimestrales.csv` (suma de cuatro trimestres).

Uso:
    python actualizar_pares.py                  # descarga y reconstruye el CSV
    python actualizar_pares.py --sin-descarga   # reconstruye con los JSON locales de data/raw/
"""
import argparse
import json
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

RAIZ = Path(__file__).parent
CRUDOS = RAIZ / "data" / "raw"
CSV = RAIZ / "data" / "pares_anuales.csv"
ESTADOS_TESLA = RAIZ / "data" / "estados_financieros_trimestrales.csv"
PARES = {"General Motors": "0001467858", "Ford": "0000037996", "Rivian": "0001874178", "Lucid": "0001811210"}
DESDE = 2019
MILLON = 1e6
FORMULARIOS = ["10-K", "10-K/A"]

# Etiquetas us-gaap por partida, en orden de preferencia: se usa la primera que exista.
ETIQUETAS = {
    "ingresos": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"],
    "utilidad_operativa": ["OperatingIncomeLoss"],
    "utilidad_neta": ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "ProfitLoss"],
    "gastos_id": ["ResearchAndDevelopmentExpense"],
    "flujo_operativo": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets",
              "PaymentsForCapitalImprovements"],
}
COLUMNAS = ["empresa", "anio", *ETIQUETAS]


def descargar(nombre, cik):
    """Baja el JSON de hechos financieros de una empresa."""
    load_dotenv()
    user_agent = os.getenv("SEC_USER_AGENT")
    if not user_agent:
        raise SystemExit("Falta SEC_USER_AGENT en el archivo .env")
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    respuesta = requests.get(url, headers={"User-Agent": user_agent}, timeout=30)
    respuesta.raise_for_status()
    CRUDOS.mkdir(parents=True, exist_ok=True)
    ruta = CRUDOS / f"{nombre.lower().replace(' ', '_')}_companyfacts.json"
    ruta.write_text(json.dumps(respuesta.json()), encoding="utf-8")
    print(f"Guardado: {ruta.relative_to(RAIZ)}")


def _una_etiqueta(hechos, etiqueta):
    """Valor anual (millones de USD) de una sola etiqueta, o serie vacía."""
    if etiqueta not in hechos:
        return pd.Series(dtype=float)
    df = pd.DataFrame(hechos[etiqueta]["units"].get("USD", []))
    if df.empty or "start" not in df.columns:
        return pd.Series(dtype=float)
    df = df[df["form"].isin(FORMULARIOS)].copy()
    df["fin"], df["inicio"] = pd.to_datetime(df["end"]), pd.to_datetime(df["start"])
    df = df[((df["fin"] - df["inicio"]).dt.days >= 355) & (df["fin"].dt.month == 12) & (df["fin"].dt.day == 31)]
    if df.empty:
        return pd.Series(dtype=float)
    df = df.sort_values("filed").drop_duplicates(subset="fin", keep="last")
    return (df.set_index(df["fin"].dt.year)["val"] / MILLON).sort_index()


def serie_anual(datos, etiquetas):
    """Valor del año completo (cierre al 31 de diciembre, formulario 10-K) en millones de USD.

    Las etiquetas se combinan en orden: cada año toma el valor de la primera que lo tenga, porque una
    empresa puede cambiar de etiqueta con los años (por ejemplo, Ford con los ingresos de 2025).
    """
    hechos = datos["facts"].get("us-gaap", {})
    resultado = pd.Series(dtype=float)
    for etiqueta in etiquetas:
        resultado = resultado.combine_first(_una_etiqueta(hechos, etiqueta))
    return resultado.sort_index()


def tabla_empresa(nombre, datos):
    """Una fila por año con las seis partidas de una empresa."""
    columnas = {col: serie_anual(datos, etiquetas) for col, etiquetas in ETIQUETAS.items()}
    tabla = pd.DataFrame(columnas)
    tabla = tabla[tabla.index >= DESDE].dropna(how="all")
    tabla.insert(0, "empresa", nombre)
    tabla.index.name = "anio"
    return tabla.reset_index()


def tabla_tesla():
    """Tesla por año: suma de los cuatro trimestres (solo años completos)."""
    df = pd.read_csv(ESTADOS_TESLA)
    df["anio"] = df["fecha_fin"].str[:4].astype(int)
    df = df.rename(columns={"ingresos_totales": "ingresos"})
    columnas = [c for c in ETIQUETAS if c in df.columns]
    completos = df.groupby("anio").filter(lambda g: len(g) == 4)
    anual = completos.groupby("anio")[columnas].sum(min_count=4).reset_index()
    anual = anual[anual["anio"] >= DESDE]
    anual.insert(0, "empresa", "Tesla")
    return anual


def construir():
    """Junta Tesla y los pares en una sola tabla."""
    partes = [tabla_tesla()]
    for nombre in PARES:
        ruta = CRUDOS / f"{nombre.lower().replace(' ', '_')}_companyfacts.json"
        partes.append(tabla_empresa(nombre, json.loads(ruta.read_text(encoding="utf-8"))))
    tabla = pd.concat(partes, ignore_index=True)
    return tabla[COLUMNAS].sort_values(["empresa", "anio"]).reset_index(drop=True)


def reporte(tabla):
    """Muestra qué partidas faltan por empresa, para detectar etiquetas distintas."""
    print("\nCOBERTURA (años con dato por partida)")
    for empresa, grupo in tabla.groupby("empresa"):
        detalle = ", ".join(f"{c}:{grupo[c].notna().sum()}/{len(grupo)}" for c in ETIQUETAS)
        print(f"  {empresa:15} {int(grupo['anio'].min())}-{int(grupo['anio'].max())}  {detalle}")


def main():
    parser = argparse.ArgumentParser(description="Actualiza el CSV de pares desde la SEC.")
    parser.add_argument("--sin-descarga", action="store_true")
    if not parser.parse_args().sin_descarga:
        for nombre, cik in PARES.items():
            descargar(nombre, cik)
    tabla = construir()
    reporte(tabla)
    tabla.to_csv(CSV, index=False, float_format="%.3f")
    print(f"\nCSV: {CSV.relative_to(RAIZ)} ({len(tabla)} filas)")


if __name__ == "__main__":
    main()
