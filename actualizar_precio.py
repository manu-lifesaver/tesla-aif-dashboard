"""Descarga la cotización diaria de Tesla (datos públicos, sin clave) y las acciones en circulación.

Escribe `data/precio_tsla.csv` (cierres diarios de los últimos cinco años, ajustados por splits) y
`data/acciones_tsla.json` (acciones en circulación del último reporte ante la SEC, tomadas de
`data/raw/tesla_companyfacts.json`, que baja `actualizar_datos.py`).

Uso:
    python actualizar_precio.py
Solo contiene datos públicos de mercado de Tesla; no usa ni guarda información de ninguna cuenta.
"""
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).parent
PRECIO = RAIZ / "data" / "precio_tsla.csv"
ACCIONES = RAIZ / "data" / "acciones_tsla.json"
CRUDO_SEC = RAIZ / "data" / "raw" / "tesla_companyfacts.json"
NAVEGADOR = {"User-Agent": "Mozilla/5.0"}


def desde_stooq():
    """CSV diario de Stooq (fecha, cierre)."""
    r = requests.get("https://stooq.com/q/d/l/?s=tsla.us&i=d", headers=NAVEGADOR, timeout=30)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    if "Close" not in df.columns:
        raise ValueError("Stooq no devolvió precios (puede exigir clave).")
    return df.rename(columns={"Date": "fecha", "Close": "cierre"})[["fecha", "cierre"]]


def desde_yahoo():
    """Gráfico diario de Yahoo Finance (fecha, cierre)."""
    url = "https://query1.finance.yahoo.com/v8/finance/chart/TSLA?range=5y&interval=1d"
    r = requests.get(url, headers=NAVEGADOR, timeout=30)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    fechas = pd.to_datetime(res["timestamp"], unit="s").normalize()
    return pd.DataFrame({"fecha": fechas, "cierre": res["indicators"]["quote"][0]["close"]})


def acciones_en_circulacion():
    """Último dato de acciones en circulación que Tesla declara en su 10-K o 10-Q."""
    datos = json.loads(CRUDO_SEC.read_text(encoding="utf-8"))
    filas = datos["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]
    ultima = max(filas, key=lambda f: (f["end"], f["filed"]))
    return {"acciones_millones": ultima["val"] / 1e6, "fecha": ultima["end"], "reporte": ultima["form"],
            "fuente": "SEC EDGAR, dei:EntityCommonStockSharesOutstanding"}


def main():
    errores = []
    for nombre, funcion in (("Stooq", desde_stooq), ("Yahoo Finance", desde_yahoo)):
        try:
            precios = funcion()
            fuente = nombre
            break
        except Exception as error:  # noqa: BLE001 - se prueba la siguiente fuente
            errores.append(f"{nombre}: {error}")
    else:
        raise SystemExit("No se pudo descargar el precio:\n  " + "\n  ".join(errores))

    precios["fecha"] = pd.to_datetime(precios["fecha"])
    precios = precios.dropna()
    precios = precios[precios["fecha"] >= precios["fecha"].max() - pd.DateOffset(years=5)]
    precios.assign(fuente=fuente, descargado=datetime.now(timezone.utc).strftime("%Y-%m-%d")).to_csv(
        PRECIO, index=False, float_format="%.4f", date_format="%Y-%m-%d")
    print(f"Precio ({fuente}): {len(precios)} cierres hasta {precios['fecha'].max():%Y-%m-%d}; "
          f"último {precios['cierre'].iloc[-1]:.2f} USD")
    if not CRUDO_SEC.exists():  # p. ej. en GitHub Actions: se conserva el dato de acciones ya versionado
        print("Sin datos crudos de la SEC: se conserva data/acciones_tsla.json")
        return
    acciones = acciones_en_circulacion()
    ACCIONES.write_text(json.dumps(acciones, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Acciones: {acciones['acciones_millones']:,.0f} millones al {acciones['fecha']} ({acciones['reporte']})")


if __name__ == "__main__":
    main()
