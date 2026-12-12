"""Capítulo 11: tamaño del mercado de cada rama y parte de Tesla donde se puede medir."""
import plotly.graph_objects as go
import streamlit as st

import mercado
import negocio
from capitulos.comun import ENTRA, enlace as _enlace, estilo


@st.cache_data
def _datos():
    return mercado.cargar_mercado()


def mostrar(m, o):
    """Una ficha por rama y un gráfico con las partes de mercado medibles."""
    datos = _datos()
    ramas = {r["clave"]: r for r in negocio.cargar_negocio()["ramas"]}
    st.header("11. Mercado por rama")
    st.write("Cada rama de Tesla juega en un mercado distinto, con su tamaño y su ritmo. Aquí se ve qué tan grande es cada "
             "uno y, donde existe un dato, qué parte tiene Tesla. Las cifras vienen de firmas de investigación y de prensa "
             "especializada, no de la SEC, y a veces no coinciden entre sí.")
    for rama in datos["ramas"]:
        info = ramas[rama["clave"]]
        with st.container(border=True):
            st.subheader(info["nombre"])
            st.caption(f"Madurez: {info['madurez']}")
            for ind in rama["tamano"]:
                st.markdown(f"- **{ind['indicador']} ({ind['anio']}):** {ind['valor']}")
                if o.experto:
                    st.caption("Fuentes: " + " · ".join(_enlace(u) for u in ind["fuentes"]))
            st.write(rama["lectura"])
            if o.experto and rama.get("tesla_fuentes"):
                st.caption("Fuentes sobre Tesla: " + " · ".join(_enlace(u) for u in rama["tesla_fuentes"]))
    st.subheader("Qué parte tiene Tesla donde se puede medir")
    cuotas = datos["cuotas"]
    nombres = [ramas[c["rama"]]["nombre"] for c in cuotas]
    valores = [mercado.porcentaje(c) for c in cuotas]
    figura = go.Figure(go.Bar(y=nombres, x=valores, orientation="h", marker_color=ENTRA,
                              text=[f"{v:.1f}%" for v in valores], textposition="auto"))
    figura.update_xaxes(title="Parte de Tesla (%)", range=[0, 100])
    figura.update_yaxes(autorange="reversed")
    estilo(figura, altura=320)
    st.plotly_chart(figura)
    st.caption("Las barras no se pueden comparar entre sí: cada una usa su propia base, año y alcance geográfico.")
    for c, nombre in zip(cuotas, nombres):
        st.markdown(f"- **{nombre}:** {c['base']} ({c['anio']}). {c['nota']}")
    with st.expander("Fuentes del capítulo"):
        for url in mercado.fuentes(datos):
            st.markdown(f"- {_enlace(url)}")
    st.info("Análisis descriptivo, no una recomendación de compra ni de venta. Los tamaños de mercado son estimaciones de "
            "terceros y los pronósticos (por ejemplo, de chips o humanoides) cambian mucho de una firma a otra.")
