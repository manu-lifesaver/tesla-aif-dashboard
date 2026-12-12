"""Capítulo 2: cómo cambió el modelo de negocio de Tesla en cada etapa (Business Model Canvas)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import metricas
import modelo_negocio
from capitulos.comun import ENTRA, SALE, enlace as _enlace, estilo

ETIQUETA = {"Base": ":violet[Punto de partida]", "Nuevo": ":green[Nuevo]",
            "Cambia": ":orange[Cambia]", "Se mantiene": ":blue[Se mantiene]"}
ICONO = {"Base": "🟣", "Nuevo": "🟢", "Cambia": "🟠", "Se mantiene": "🔵"}
GRIS = "#8d8d8d"
PUNTO_DE_PARTIDA = "#7b5ea7"


@st.cache_data
def _datos():
    return modelo_negocio.cargar_canvas()


def _celda(datos, etapa, valores, clave, experto):
    """Un bloque del canvas: nombre, pregunta, cómo cambió y el texto con su evidencia."""
    meta = next(b for b in datos["bloques"] if b["clave"] == clave)
    bloque = etapa["bloques"][clave]
    with st.container(border=True):
        st.markdown(f"**{meta['nombre']}**  \n{ETIQUETA[bloque['cambio']]}")
        st.markdown(f"**{bloque['resumen']}**")
        st.caption(modelo_negocio.texto(bloque, valores))
        if experto:
            st.caption("Fuentes: " + " · ".join(_enlace(u) for u in bloque["fuentes"]))


def _lienzo(datos, nombre, m, experto):
    """El canvas clásico de nueve bloques: operación a la izquierda, clientes a la derecha, dinero abajo."""
    etapa = datos["etapas"][nombre]
    inicio, fin = next((i, f) for i, f, n, _ in metricas.ETAPAS if n == nombre)
    valores = modelo_negocio.cifras(m, inicio, fin)
    st.markdown(f"#### {nombre}: {etapa['frase']}")
    st.caption("Los textos describen la etapa completa; no cambian con el periodo de la barra lateral.")
    socios, actividades, propuesta, clientes = st.columns([1, 1, 1.15, 1])
    with socios:
        _celda(datos, etapa, valores, "socios", experto)
    with actividades:
        _celda(datos, etapa, valores, "actividades", experto)
        _celda(datos, etapa, valores, "recursos", experto)
    with propuesta:
        _celda(datos, etapa, valores, "propuesta", experto)
    with clientes:
        _celda(datos, etapa, valores, "relaciones", experto)
        _celda(datos, etapa, valores, "canales", experto)
    _celda(datos, etapa, valores, "segmentos", experto)
    costos, ingresos = st.columns(2)
    with costos:
        _celda(datos, etapa, valores, "costos", experto)
    with ingresos:
        _celda(datos, etapa, valores, "ingresos", experto)
    c1, c2, c3 = st.columns(3)
    c1.metric("Ventas de 12 meses al cierre", f"{valores['ventas_fin'] / 1000:,.1f} mil M USD",
              help=f"Cierre: {valores['periodo_fin']}")
    c2.metric("Investigación y desarrollo / ventas", f"{valores['id_ventas_fin']:.1%}")
    c3.metric("Inversión en activos (capex) / ventas", f"{valores['capex_ventas_fin']:.1%}")
    with st.expander("Fuentes de esta etapa"):
        for url in modelo_negocio.fuentes(etapa):
            st.markdown(f"- {_enlace(url)}")


def _cambios(datos):
    """Cuánto del modelo cambia en cada etapa y en qué bloques."""
    filas = modelo_negocio.matriz_cambios(datos)
    etapas = [f["etapa"] for f in filas]
    figura = go.Figure()
    for cambio, color in (("Base", PUNTO_DE_PARTIDA), ("Nuevo", ENTRA), ("Cambia", SALE), ("Se mantiene", GRIS)):
        figura.add_bar(x=etapas, y=[f[cambio] for f in filas], name=cambio, marker_color=color)
    figura.update_layout(barmode="stack")
    figura.update_yaxes(title="Bloques del canvas (de 9)", dtick=1)
    estilo(figura)
    st.plotly_chart(figura)
    movimiento = {f["etapa"]: f["Nuevo"] + f["Cambia"] for f in filas if f["Base"] == 0}
    tope = max(movimiento.values())
    mayores = [e for e, v in movimiento.items() if v == tope]
    st.write(f"**Etapas con más cambios:** {' y '.join(mayores)}, con {tope} de 9 bloques nuevos o modificados."
             if len(mayores) > 1 else
             f"**Etapa con más cambios:** {mayores[0]}, con {tope} de 9 bloques nuevos o modificados.")

    nombres = {b["clave"]: b["nombre"] for b in datos["bloques"]}
    tabla = pd.DataFrame({"Bloque": [nombres[b["clave"]] for b in datos["bloques"]]})
    for etapa, contenido in datos["etapas"].items():
        tabla[etapa] = [f"{ICONO[contenido['bloques'][b['clave']]['cambio']]} "
                        f"{contenido['bloques'][b['clave']]['cambio']}" for b in datos["bloques"]]
    st.dataframe(tabla, hide_index=True)
    st.caption("🟣 punto de partida · 🟢 aparece algo nuevo · 🟠 el bloque se transforma · 🔵 se mantiene "
               "respecto de la etapa anterior. La clasificación de cada celda es un criterio del análisis, "
               "justificado con el texto y las fuentes de la etapa.")


def mostrar(m, o):
    """Canvas por etapa, selector y matriz de cambios."""
    datos = _datos()
    st.header("2. Cómo cambió el modelo de negocio, etapa por etapa")
    st.write(
        "El **Business Model Canvas** resume un negocio en nueve bloques: a quién sirve, qué ofrece, "
        "cómo llega al cliente, de dónde sale el dinero y qué necesita para operar. Aquí se rellena una vez "
        "por cada etapa de la historia de Tesla, para ver *qué parte del negocio cambió y cuándo*.")
    with st.expander("Cómo leer el canvas"):
        st.markdown(
            "- **Izquierda:** lo que Tesla necesita (socios, actividades y recursos).\n"
            "- **Centro:** lo que ofrece (propuesta de valor).\n"
            "- **Derecha:** cómo se relaciona con quien compra (relaciones, canales y segmentos).\n"
            "- **Abajo:** lo que cuesta y lo que cobra (costos e ingresos).\n"
            "- Cada celda dice si es **nueva**, si **cambia**, o si **se mantiene** frente a la etapa anterior.")
    etapas = list(datos["etapas"])
    elegida = st.radio("Etapa", etapas, horizontal=True)
    _lienzo(datos, elegida, m, o.experto)
    st.subheader("Qué cambió entre etapas")
    _cambios(datos)
    st.info("Los textos describen lo que cada etapa hizo y se apoyan en fuentes públicas; no son una "
            "recomendación de compra ni de venta. Algunas fechas y cifras provienen de prensa especializada "
            "y están enlazadas en cada etapa.")
