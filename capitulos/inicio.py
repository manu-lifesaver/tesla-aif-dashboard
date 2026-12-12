"""Portada: qué es la app, lo más importante hoy y cifras clave."""
import pandas as pd
import streamlit as st

import metricas
from catalogo import delta_puntos, texto_mil_m, texto_pct


def mostrar(m, o):
    """Portada con hallazgos automáticos y cuatro cifras clave."""
    st.title("Tesla en cifras: su historia a través de los estados financieros")
    st.write(
        "Esta aplicación sirve para entender cómo ha cambiado Tesla desde 2010 y para aprender "
        "qué se puede descubrir al analizar los estados financieros de una empresa. "
        "Cada capítulo responde una pregunta con datos públicos de la SEC.")
    st.caption("Es un análisis descriptivo y educativo: no es una recomendación de compra o venta.")

    periodo_fin = m.df.loc[o.fecha_fin, "periodo"]
    st.subheader(f"Lo más importante al cierre de {periodo_fin}")
    posicion = m.df.index.get_loc(o.fecha_fin)
    encontrados = metricas.hallazgos(m, o.fecha_fin)
    if posicion < 4:
        st.info("Con este periodo no hay suficiente historia: se necesitan cuatro trimestres previos.")
    elif not encontrados:
        st.info("En este trimestre no se cumple ninguna de las reglas automáticas.")
    for codigo, frase in encontrados:
        st.info(f"**{codigo}** · {frase}" if o.experto else frase)

    with st.expander("¿Por qué veo estos mensajes?"):
        st.write("La app revisa cuatro reglas automáticas comparando los últimos 12 meses con los de hace un año. "
                 "Solo se muestran las que se cumplen.")
        for codigo, titulo, regla in metricas.REGLAS:
            st.markdown(f"- **{codigo}. {titulo}.**" + (f" {regla}" if o.experto else ""))
        if not o.experto:
            st.caption("Activa el modo experto para ver la regla exacta y sus umbrales.")

    previa = m.df.index[posicion - 4] if posicion >= 4 else None

    def antes(tabla, columna):
        return tabla.loc[previa, columna] if previa is not None else float("nan")

    ingresos_ahora = m.ttm.loc[o.fecha_fin, "ingresos_totales"]
    ingresos_antes = antes(m.ttm, "ingresos_totales")
    fcf_ahora = m.caja_ttm.loc[o.fecha_fin, "fcf"]
    fcf_antes = antes(m.caja_ttm, "fcf")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ventas, últimos 12 meses (USD)", texto_mil_m(ingresos_ahora),
              texto_pct(ingresos_ahora / ingresos_antes - 1, True) + " vs. un año antes"
              if pd.notna(ingresos_antes) and ingresos_antes > 0 else None)
    c2.metric("Margen operativo (12 meses)", texto_pct(m.rent_ttm.loc[o.fecha_fin, "margen_operativo"]),
              delta_puntos(m.rent_ttm.loc[o.fecha_fin, "margen_operativo"], antes(m.rent_ttm, "margen_operativo")))
    c3.metric("Efectivo libre, 12 meses (USD)", texto_mil_m(fcf_ahora),
              texto_mil_m(fcf_ahora - fcf_antes, True) if pd.notna(fcf_antes) else None)
    c4.metric("ROE (12 meses)", texto_pct(m.eficiencia.loc[o.fecha_fin, "roe"]),
              delta_puntos(m.eficiencia.loc[o.fecha_fin, "roe"], antes(m.eficiencia, "roe")),
              help="Rendimiento para el accionista: utilidad neta entre capital contable.")

    st.caption("mil M = mil millones. Por ejemplo, 103.6 mil M son 103,600 millones de dólares.")
    st.divider()
    st.markdown(
        "**Cómo recorrerla:** empieza por *La historia*, sigue con *Cómo se financió el crecimiento* "
        "y *Economías de escala*, y usa el *Laboratorio* para explorar cualquier métrica por tu cuenta.")
