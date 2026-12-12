"""Capítulo 1: la historia de Tesla en cinco etapas, con hechos y fuentes."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import metricas
import narrativa
from capitulos.comun import ENTRA, estilo, sombrear_etapas, tinta, tinta_inversa
from catalogo import texto_mil_m

RUTA_EVENTOS = Path(__file__).parent.parent / "data" / "linea_de_tiempo.csv"


@st.cache_data
def cargar_eventos():
    """Eventos estratégicos verificados en fuentes públicas."""
    return pd.read_csv(RUTA_EVENTOS, parse_dates=["fecha"]).sort_values("fecha")


def mostrar(m, o):
    """Ingresos en escala logarítmica con las etapas y los eventos que las explican."""
    st.header("1. Cómo se transformó Tesla")
    st.write(
        "Los ingresos de Tesla multiplicaron su tamaño muchas veces. Para ver todo el recorrido en una "
        "misma gráfica se usa una escala logarítmica: cada marca vale diez veces la anterior, "
        "así que una línea recta significa crecimiento constante en porcentaje.")

    ingresos = m.ttm["ingresos_totales"].loc[o.fecha_ini:o.fecha_fin].dropna().rename("Ventas de 12 meses (millones USD)").reset_index()
    figura = px.line(ingresos, x="fecha_fin", y="Ventas de 12 meses (millones USD)", log_y=True,
                     labels={"fecha_fin": "Cierre del trimestre"}, color_discrete_sequence=[ENTRA])
    sombrear_etapas(figura)
    eventos = cargar_eventos()
    serie = m.ttm["ingresos_totales"].loc[o.fecha_ini:o.fecha_fin].dropna()
    visibles = eventos[(eventos["fecha"] >= serie.index.min()) & (eventos["fecha"] <= serie.index.max())]
    if not visibles.empty:
        y = [serie.iloc[serie.index.get_indexer([f], method="nearest")[0]] for f in visibles["fecha"]]
        figura.add_scatter(x=visibles["fecha"], y=y, mode="markers", name="Hechos clave",
                           marker=dict(size=10, symbol="diamond", color=tinta(), line=dict(width=1.5, color=tinta_inversa())),
                           text=visibles["titulo"], hovertemplate="%{text}<extra></extra>")
    figura.update_traces(hovertemplate="%{y:,.0f} millones USD<extra></extra>", selector=dict(mode="lines"))
    figura.update_yaxes(tickvals=[100, 1000, 10000, 100000],
                        ticktext=["100 M", "1 mil M", "10 mil M", "100 mil M"], title="Ventas de 12 meses (USD)")
    figura.update_xaxes(range=[o.fecha_ini, o.fecha_fin])
    estilo(figura, f"Ventas de Tesla de los últimos 12 meses, {o.fecha_ini.year}–{o.fecha_fin.year}")
    st.plotly_chart(figura)
    st.caption("Los puntos rojos son los hechos de la lista de abajo. Las franjas son etapas propuestas para ordenar la lectura de los datos; no son cortes oficiales de la empresa.")

    st.subheader("Las cinco etapas en cifras")
    resumen = metricas.resumen_por_etapa(m, o.fecha_ini, o.fecha_fin)
    for inicio, fin, nombre, idea in metricas.ETAPAS:
        with st.expander(f"{nombre} ({inicio[:4]}–{fin[:4]})", expanded=False):
            st.write(idea)
            que_paso, que_significan = narrativa.narrativa(m, inicio, fin, nombre)
            st.markdown("**Qué pasó**")
            st.write(que_paso)
            if nombre in resumen.index:
                fila = resumen.loc[nombre]
                c1, c2, c3 = st.columns(3)
                c1.metric("Ventas acumuladas (USD)", texto_mil_m(fila["ingresos_totales"]))
                c2.metric("Utilidad neta acumulada (USD)", texto_mil_m(fila["utilidad_neta"]))
                c3.metric("Efectivo libre acumulado (USD)", texto_mil_m(fila["flujo_libre"]))
                st.caption("mil M = mil millones de dólares. Estas tres cifras se ajustan al periodo elegido en la barra lateral.")
            st.markdown("**Qué significan las cifras**")
            st.write(que_significan)
            st.caption("El texto describe la etapa completa, sin importar el periodo elegido. «Efectivo libre» = efectivo de la operación menos capex.")

    st.subheader("Los hechos que explican las cifras")
    eventos = eventos[(eventos["fecha"] >= o.fecha_ini - pd.offsets.QuarterEnd(1)) & (eventos["fecha"] <= o.fecha_fin)
                      | (eventos["fecha"] < m.df.index.min())]
    for _, evento in eventos.iterrows():
        st.markdown(f"**{evento['fecha']:%Y-%m}** · **{evento['titulo']}** — {evento['descripcion']} "
                    f"([fuente]({evento['fuente']}))")
    if o.experto:
        st.subheader("Cifras por etapa")
        tabla = resumen.copy()
        tabla.columns = ["Ventas", "Efectivo operativo", "Capex", "Utilidad neta", "Efectivo libre", "Operación / capex"]
        st.dataframe(tabla.round(2))
        st.caption("Millones de USD acumulados en cada etapa, dentro del periodo elegido.")
    st.caption("Cada hecho cita su fuente. Las cifras de las gráficas salen de los reportes 10-Q y 10-K ante la SEC.")
