"""Pruebas de los datos cualitativos: cada dato lleva fuente, y las cifras son coherentes con los estados financieros."""
import pandas as pd
import pytest

import negocio

DATOS = negocio.cargar_negocio()


def test_toda_cifra_tiene_fuente_https():
    urls = list(negocio.fuentes(DATOS))
    assert len(urls) > 40
    assert all(u.startswith("https://") for u in urls)


def test_seis_ramas_con_rivales():
    ramas = DATOS["ramas"]
    assert len(ramas) == 6
    for r in ramas:
        assert 2 <= len(r["rivales"]) <= 3, r["nombre"]
        assert r["estado"] and r["vigilar"] and r["en_estados"]


def test_autos_incluye_byd():
    autos = next(r for r in DATOS["ramas"] if r["clave"] == "autos")
    assert "BYD" in [v["nombre"] for v in autos["rivales"]]


def test_foda_completo_y_con_evidencia():
    for cuadrante in negocio.CUADRANTES:
        puntos = DATOS["foda"][cuadrante]
        assert len(puntos) >= 3
        assert all(p["evidencia"] and p["fuente"] for p in puntos)


def test_segmentos_suman_los_ingresos_de_2025():
    """La suma de los dos segmentos de 2025 debe coincidir con los ingresos anuales del CSV."""
    df = pd.read_csv("data/estados_financieros_trimestrales.csv")
    ingresos = df.loc[df["periodo"].str.startswith("2025"), "ingresos_totales"].sum()
    total = negocio.segmentos(DATOS).query("anio == 2025")["ingresos"].sum()
    assert total == pytest.approx(ingresos, abs=5)


def test_lineas_2025_cuadran_con_los_segmentos():
    lineas = pd.DataFrame(DATOS["lineas_2025"])
    por_segmento = lineas.groupby("segmento")["ingresos"].sum()
    tabla = negocio.segmentos(DATOS).query("anio == 2025").set_index("segmento")["ingresos"]
    for segmento in ("Automotriz", "Energía"):
        assert por_segmento[segmento] == pytest.approx(tabla[segmento], abs=20)


def test_margen_y_peso_de_energia():
    tabla = negocio.segmentos(DATOS)
    energia = tabla.query("segmento == 'Energía' and anio == 2025").iloc[0]
    assert energia["margen_bruto"] == pytest.approx(0.2977, abs=1e-3)
    peso = negocio.peso_en_utilidad_bruta(tabla, 2025)
    assert peso.sum() == pytest.approx(1.0)
    assert peso["Energía"] == pytest.approx(0.222, abs=1e-3)


def test_comparativos_con_tesla():
    for comparativo in DATOS["comparativos"].values():
        assert "Tesla" in [d["nombre"] for d in comparativo["datos"]]
