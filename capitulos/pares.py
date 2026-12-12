"""Capítulo 8: Tesla frente a sus pares que reportan a la SEC."""
import plotly.graph_objects as go
import streamlit as st

import pares
from capitulos.comun import ENTRA, estilo

COLORES = {"Tesla": ENTRA, "General Motors": "#e8833a", "Ford": "#8d8d8d", "Rivian": "#2f9e6f", "Lucid": "#b2182b"}


@st.cache_data
def _datos():
    df = pares.cargar_pares()
    return None if df is None else pares.razones(df)


def mostrar(m, o):
    """Líneas por empresa para una razón elegida, tabla del último año y advertencias."""
    st.header("8. Tesla frente a sus pares")
    st.write("Las cifras de Tesla se comparan con las de otras fabricantes que reportan a la SEC, "
             "con las mismas razones sobre ventas. Así se ve si lo que parece normal en Tesla lo es en el sector.")
    df = _datos()
    if df is None:
        st.info("Todavía no se han descargado los datos de los pares. Ejecuta `python actualizar_pares.py` "
                "y vuelve a abrir la app.")
        return
    clave = st.selectbox("Razón a comparar", list(pares.RAZONES), format_func=lambda k: pares.RAZONES[k][0])
    figura = go.Figure()
    for empresa in pares.EMPRESAS:
        parte = df[(df["empresa"] == empresa)].dropna(subset=[clave])
        if parte.empty:
            continue
        figura.add_scatter(x=parte["anio"], y=parte[clave], mode="lines+markers", name=empresa,
                           line={"color": COLORES[empresa], "width": 4 if empresa == "Tesla" else 2})
    figura.update_yaxes(title=pares.RAZONES[clave][0], tickformat=".0%")
    figura.update_xaxes(title="Año", dtick=1)
    estilo(figura, altura=420)
    st.plotly_chart(figura)
    anio = pares.ultimo_anio(df, clave)
    if anio is None:
        st.warning("Con los datos disponibles ninguna razón tiene tres empresas para comparar.")
        return
    tabla = pares.posiciones(df, clave, anio)
    st.subheader(f"Posiciones en {anio}")
    mostrar_tabla = tabla.assign(**{pares.RAZONES[clave][0]: tabla[clave].map("{:.1%}".format)})
    st.dataframe(mostrar_tabla[["empresa", pares.RAZONES[clave][0]]].rename(columns={"empresa": "Empresa"}),
                 hide_index=True)
    puesto = tabla.index[tabla["empresa"] == "Tesla"]
    if len(puesto):
        st.write(f"**Lectura:** en {anio}, Tesla ocupa el lugar {puesto[0] + 1} de {len(tabla)} "
                 f"en «{pares.RAZONES[clave][0].lower()}», contando de la razón más alta a la más baja "
                 "(más alta no siempre significa mejor: en capex o I+D significa que gasta más por dólar vendido).")
    with st.expander("Cómo leer la comparación"):
        st.markdown(
            "- General Motors y Ford incluyen sus brazos financieros (crédito para compradores), "
            "que inflan ingresos y flujo operativo frente a Tesla.\n"
            "- Rivian y Lucid están en etapa de arranque: pierden dinero y gastan mucho en inversión; "
            "se parecen más a Tesla de 2012–2016 que a Tesla de hoy.\n"
            "- Los márgenes se calculan con la utilidad operativa y neta que cada empresa reporta; "
            "una empresa puede incluir partidas extraordinarias en un año.\n"
            "- General Motors no etiqueta su gasto en I+D en los datos de la SEC, así que no aparece en esa razón.\n"
            "- Si una empresa no usa la etiqueta contable esperada para una partida, esa razón queda vacía.")
    with st.expander("Datos y fuente"):
        st.markdown("Reportes 10-K de cada empresa ante la SEC (EDGAR, API companyfacts), en millones de dólares. "
                    "Tesla es la suma de sus cuatro trimestres. Generado con `actualizar_pares.py`.")
        st.dataframe(df, hide_index=True)
    st.info("Comparación descriptiva: no es una recomendación de compra ni de venta.")
