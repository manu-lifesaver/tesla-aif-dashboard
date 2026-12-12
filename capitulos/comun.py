"""Piezas compartidas por los capítulos."""
from dataclasses import dataclass
from urllib.parse import urlparse

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import metricas


@dataclass
class Opciones:
    """Lo que el usuario eligió en la barra lateral."""
    fecha_ini: pd.Timestamp
    fecha_fin: pd.Timestamp
    usar_ttm: bool
    experto: bool
    tabla: pd.DataFrame


# Paleta fija: cada color tiene una sola función en toda la app
ENTRA = "#2b6cb0"   # azul: lo que entra (ventas, efectivo que genera la operación)
SALE = "#e8833a"    # naranja: lo que sale (capex, gastos)
HOY = "#FFD700"     # dorado: el trimestre más reciente
# Escala de temperatura: azul (frío, antiguo) a rojo (cálido, reciente), sin centro pálido
ESCALA_TEMPERATURA = [[0.0, "#2b5fa8"], [0.35, "#6aa5d8"], [0.55, "#f6c344"], [0.8, "#e8833a"], [1.0, "#b2182b"]]


def es_oscuro():
    """True si el usuario ve la app con tema oscuro."""
    try:
        return st.context.theme.type == "dark"
    except Exception:  # pylint: disable=broad-except
        return False


def tinta():
    """Color de líneas y textos neutros: blanco en tema oscuro, casi negro en claro."""
    return "white" if es_oscuro() else "#111111"


def tinta_inversa():
    """Color de texto que contrasta con `tinta()` (para etiquetas con fondo neutro)."""
    return "#111111" if es_oscuro() else "white"


def estrella(figura, x, y, nombre="Último trimestre"):
    """Estrella dorada con borde que se ve sobre fondo claro y oscuro."""
    borde = "white" if es_oscuro() else "black"
    figura.add_scatter(x=[x], y=[y], mode="markers", name=nombre, hoverinfo="skip",
                       marker=dict(symbol="star", size=18, color=HOY, line=dict(width=1.5, color=borde)))
    return figura


def sombrear_etapas(figura, con_texto=True):
    """Pinta cada etapa como una franja gris alternada, para dejar el color a los datos."""
    for i, (inicio, fin, nombre, _) in enumerate(metricas.ETAPAS):
        opciones = dict(annotation_text=nombre.split(". ")[1], annotation_position="top left",
                        annotation_font_size=10) if con_texto else {}
        figura.add_vrect(x0=inicio, x1=fin, fillcolor="#808080", opacity=0.20 if i % 2 == 0 else 0.07,
                         layer="below", line_width=0, **opciones)
    return figura


def figura_vacia(texto):
    """Figura con un mensaje, para cuando no hay datos que graficar."""
    figura = go.Figure()
    figura.add_annotation(text=texto, showarrow=False)
    return figura


def estilo(figura, titulo=None, altura=460):
    """Estilo común: fondo limpio, leyenda horizontal debajo y márgenes compactos."""
    figura.update_layout(
        template="plotly_dark" if es_oscuro() else "plotly_white", title=dict(text=titulo, x=0, font=dict(size=16)) if titulo else None,
        height=altura, margin=dict(l=10, r=10, t=60 if titulo else 30, b=10),
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0), hovermode="x unified")
    return figura


def enlace(url, texto=None):
    """Enlace cuyo texto es el sitio que publicó el dato, para distinguir a Tesla y la SEC de la prensa."""
    dominio = urlparse(url).netloc.removeprefix("www.").removeprefix("app.")
    return f"[{texto or dominio}]({url})"
