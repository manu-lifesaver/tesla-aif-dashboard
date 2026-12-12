"""Laboratorio: histograma, evolución y dispersión de cualquier métrica."""
import plotly.express as px
import streamlit as st

from capitulos.comun import ENTRA, ESCALA_TEMPERATURA, HOY, estilo, estrella, tinta, tinta_inversa
from catalogo import CATALOGO, formatear, formato_eje, nombre, panel_lectura, resumen_metrica


def mostrar(m, o):
    """Exploración libre con histograma, línea y dispersión."""
    recorte = o.tabla.loc[o.fecha_ini:o.fecha_fin]
    st.header("Laboratorio: explora tú mismo")
    st.write("Elige una métrica y mira qué tan habitual es cada valor, cómo cambió y cómo se relaciona con otra.")

    clave = st.selectbox("Elige qué medir", list(CATALOGO), index=0,
                         format_func=lambda k: nombre(k, o.experto), key="metrica_histograma")
    datos = recorte[[clave]].dropna()
    huecos = len(recorte) - len(datos)
    if huecos:
        st.warning(f"En {huecos} de {len(recorte)} trimestres del periodo elegido no hay dato para esta métrica "
                   "(por ejemplo, años con pérdidas o sin información en la fuente).")
    if datos.empty:
        st.write("No hay datos para esta métrica en el periodo elegido.")
    else:
        # Los crecimientos de los primeros años (de cientos de %) aplastan el resto: se recorta al percentil 5-95
        ver_todo = st.checkbox("Mostrar también los valores extremos", value=False, key="valores_extremos")
        visibles = datos
        if not ver_todo and len(datos) >= 20:
            bajo, alto = datos[clave].quantile([0.05, 0.95])
            visibles = datos[(datos[clave] >= bajo) & (datos[clave] <= alto)]
            st.caption(f"Se ocultan {len(datos) - len(visibles)} valores extremos para que la gráfica sea legible.")
        resumen = resumen_metrica(datos[clave], m.df["periodo"])
        figura = px.histogram(visibles, x=clave, nbins=20, labels={clave: nombre(clave, o.experto)})
        formato_eje(figura, CATALOGO[clave][2], "x")
        formato = CATALOGO[clave][2]
        figura.add_vline(x=resumen["mediana"], line_dash="dash", line_color=tinta(), line_width=2,
                         annotation_text=f"Valor típico (mediana): {formatear(resumen['mediana'], formato)}",
                         annotation_position="top", annotation_font_color=tinta_inversa(),
                         annotation_bgcolor=tinta(), annotation_font_size=12)
        figura.add_vline(x=resumen["ultimo"], line_color=HOY, line_width=3,
                         annotation_text=f"Hoy ({resumen['periodo_ultimo']}): {formatear(resumen['ultimo'], formato)}",
                         annotation_position="top", annotation_yshift=-30, annotation_font_color="#111111",
                         annotation_bgcolor=HOY, annotation_font_size=12)
        figura.update_traces(marker_color=ENTRA)
        figura.update_layout(yaxis_title="Número de trimestres", showlegend=False, bargap=0.05)
        estilo(figura, "¿Qué tan habitual es cada valor? Número de trimestres en cada rango")
        figura.update_layout(hovermode="closest")
        st.plotly_chart(figura)

        linea = px.line(datos.reindex(recorte.index).reset_index(), x="fecha_fin", y=clave,
                        labels={clave: nombre(clave, o.experto), "fecha_fin": "Cierre del trimestre"},
                        color_discrete_sequence=[ENTRA])
        formato_eje(linea, CATALOGO[clave][2], "y")
        linea.add_hline(y=resumen["mediana"], line_dash="dash", line_color=tinta(),
                        annotation_text=f"Valor típico (mediana): {formatear(resumen['mediana'], formato)}",
                        annotation_bgcolor=tinta(), annotation_font_color=tinta_inversa())
        ultimo_punto = datos[clave].dropna()
        if not ultimo_punto.empty:
            estrella(linea, ultimo_punto.index[-1], ultimo_punto.iloc[-1], "Último trimestre")
        linea.update_yaxes(title="")
        if len(visibles) < len(datos):
            margen = (visibles[clave].max() - visibles[clave].min()) * 0.08
            linea.update_yaxes(range=[visibles[clave].min() - margen, visibles[clave].max() + margen])
        estilo(linea, "Cómo ha cambiado con el tiempo")
        st.plotly_chart(linea)
        panel_lectura(st, clave, resumen, o.experto)

    st.subheader("¿Se relacionan dos medidas?")
    c_x, c_y = st.columns(2)
    claves = list(CATALOGO)
    clave_x = c_x.selectbox("Eje horizontal", claves, index=claves.index("capex_ingresos"),
                            format_func=lambda k: nombre(k, o.experto), key="eje_x")
    clave_y = c_y.selectbox("Eje vertical", claves, index=claves.index("margen_fcf"),
                            format_func=lambda k: nombre(k, o.experto), key="eje_y")
    disp = recorte[[clave_x, clave_y]].dropna().reset_index() if clave_x != clave_y else recorte.iloc[0:0]
    if disp.empty:
        st.write("Elige dos medidas distintas que tengan datos en el periodo seleccionado.")
        return
    disp["periodo"] = disp["fecha_fin"].map(m.df["periodo"])
    disp["año"] = disp["fecha_fin"].dt.year
    figura = px.scatter(disp, x=clave_x, y=clave_y, color="año", hover_name="periodo", color_continuous_scale=ESCALA_TEMPERATURA,
                        labels={clave_x: nombre(clave_x, o.experto), clave_y: nombre(clave_y, o.experto)})
    formato_eje(figura, CATALOGO[clave_x][2], "x")
    formato_eje(figura, CATALOGO[clave_y][2], "y")
    ultimo = disp.iloc[-1]
    estrella(figura, ultimo[clave_x], ultimo[clave_y])
    estilo(figura, "Cada punto es un trimestre; la estrella es el más reciente")
    figura.update_layout(hovermode="closest")
    st.plotly_chart(figura)
    rho = disp[[clave_x, clave_y]].corr(method="spearman").iloc[0, 1]
    fuerza = "muy débil" if abs(rho) < 0.2 else "débil" if abs(rho) < 0.4 else "moderada" if abs(rho) < 0.7 else "fuerte"
    sentido = "positiva (suben juntas)" if rho > 0 else "negativa (cuando una sube, la otra tiende a bajar)"
    st.info(f"Relación {fuerza} y {sentido}: correlación de rangos de {rho:+.2f}. "
            "Es una pista para investigar, no una prueba de que una cause la otra.")
    st.caption(f"{len(disp)} de {len(recorte)} trimestres tienen dato en las dos medidas.")

    if o.experto:
        st.subheader("Fórmulas")
        import pandas as pd  # pylint: disable=import-outside-toplevel
        st.dataframe(pd.DataFrame([(k, t, f) for k, (_, t, _, f) in CATALOGO.items()],
                                  columns=["Columna", "Métrica", "Fórmula"]), hide_index=True)
        st.subheader("Puente DuPont (12 meses): ROE = margen neto × rotación de activos × multiplicador de capital")
        dupont = pd.DataFrame({"margen_neto": m.rent_ttm["margen_neto"],
                               "rotacion_activos": m.eficiencia["rotacion_activos"],
                               "multiplicador_capital": m.eficiencia["multiplicador_capital"],
                               "roe": m.eficiencia["roe"]}).loc[o.fecha_ini:o.fecha_fin].dropna()
        st.dataframe(dupont.round(4))
