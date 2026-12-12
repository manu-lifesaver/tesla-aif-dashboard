"""Suma las horas del registro de actividades por área del BABOK y escribe docs/registro_actividades.md.

Uso: python resumen_horas.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).parent
AREAS = ["Elicitación y colaboración", "Análisis estratégico", "Análisis y definición del diseño",
         "Evaluación de la solución", "Planeación y monitoreo del análisis", "Gestión del ciclo de vida de requisitos"]


def resumen(ruta=RAIZ / "docs" / "registro_actividades.csv"):
    """Horas y número de actividades por área, en el orden del BABOK."""
    df = pd.read_csv(ruta)
    por_area = df.groupby("area_babok")["horas"].agg(["sum", "count"]).reindex(AREAS).fillna(0)
    return df, por_area.rename(columns={"sum": "horas", "count": "actividades"})


def escribir():
    df, por_area = resumen()
    total = por_area["horas"].sum()
    lineas = ["# Registro de actividades por área del BABOK", "",
              "Horas dedicadas a desarrollar y estudiar este proyecto, agrupadas por las seis áreas de conocimiento "
              "de IIBA (BABOK v3). Las horas se calculan a partir de las marcas de tiempo de los commits y de los archivos (tipo `por_commits`): "
              "son el tiempo transcurrido entre cambios, no un cronómetro. No se cuenta la ventana de 13:49 a 16:41, sin actividad registrada. "
              "El detalle está en `registro_actividades.csv`. Se regenera con `python resumen_horas.py`.", "",
              "| Área | Actividades | Horas | % |", "|---|---:|---:|---:|"]
    for area, fila in por_area.iterrows():
        lineas.append(f"| {area} | {int(fila['actividades'])} | {fila['horas']:.2f} | {fila['horas'] / total:.0%} |")
    lineas.append(f"| **Total** | {int(por_area['actividades'].sum())} | **{total:.2f}** | 100% |")
    (RAIZ / "docs" / "registro_actividades.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return por_area


if __name__ == "__main__":
    print(escribir())
