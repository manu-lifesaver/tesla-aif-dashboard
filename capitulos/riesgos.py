"""Capítulo 9: matriz de riesgos (probabilidad por impacto) e indicadores a vigilar."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import riesgos
from capitulos.comun import ENTRA, SALE, enlace as _enlace, estilo

GRIS = "#8d8d8d"


@st.cache_data
def _datos():
    return riesgos.cargar_riesgos()


def _matriz(lista):
    posiciones = riesgos.coordenadas(lista)
    figura = go.Figure()
    for estado, color in (("Ya ocurrió", SALE), ("Posible", ENTRA)):
        indices = [i for i, r in enumerate(lista) if r["estado"] == estado]
        figura.add_scatter(x=[posiciones[i][0] for i in indices], y=[posiciones[i][1] for i in indices],
                           mode="markers+text", name=estado, marker={"size": 14, "color": color},
                           text=[lista[i]["titulo"] for i in indices], textposition="middle right",
                           textfont={"size": 11})
    figura.update_xaxes(tickvals=list(range(4)), ticktext=list(riesgos.PROBABILIDADES), range=[-0.5, 4.6],
                        title="Probabilidad")
    figura.update_yaxes(tickvals=[0, 1, 2], ticktext=["Bajo", "Medio", "Alto"], range=[-0.5, 2.6], title="Impacto")
    estilo(figura, altura=520)
    st.plotly_chart(figura)


def mostrar(m, o):
    """Matriz, ranking e indicadores."""
    datos = _datos()
    lista = datos["riesgos"]
    st.header("9. Matriz de riesgos e indicadores a vigilar")
    st.write("Un riesgo se mide por **qué tan probable es** y **cuánto daño haría**. La matriz ordena los ocho "
             "riesgos del entorno que más pesan sobre Tesla; los marcados en naranja ya están pasando, "
             "los azules todavía son posibles. Para cada uno se indica qué dato observar para saber si empeora.")
    _matriz(lista)
    st.caption(datos["criterio"] + " Puntaje = impacto (1 a 3) × probabilidad (1 a 4, donde 4 es «ya presente»).")
    st.subheader("Ranking")
    tabla = pd.DataFrame({"Riesgo": [r["titulo"] for r in lista], "Factor": [r["factor"] for r in lista],
                          "Probabilidad": [r["probabilidad"] for r in lista],
                          "Impacto": [r["impacto"] for r in lista], "Puntaje": [r["puntaje"] for r in lista]})
    st.dataframe(tabla, hide_index=True)
    st.subheader("Qué vigilar")
    for r in lista:
        with st.expander(f"{r['titulo']} ({r['estado'].lower()})"):
            st.markdown(f"**Por qué:** {r['por_que']}")
            st.markdown(f"**Indicador a vigilar:** {r['indicador']}")
            if o.experto:
                st.caption("Fuentes: " + " · ".join(_enlace(u) for u in r["fuentes"]))
    st.info("Es un análisis descriptivo de riesgos, no una recomendación de compra ni de venta. "
            "Los indicadores se proponen como seguimiento; no son predicciones.")
