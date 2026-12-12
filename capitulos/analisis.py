"""Capítulo 5: los análisis financieros clásicos, uno por uno, aplicados a Tesla."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import metricas
from capitulos.comun import ENTRA, SALE, estilo, sombrear_etapas, tinta

# Mismo criterio que el resto de la app: azul = entra o se posee, naranja = sale o se debe
COLOR_RESULTADOS = {"Costo de ventas": "#e8833a", "Investigación y desarrollo": "#f0a868", "Ventas y administración": "#f6cd9e",
                    "Utilidad operativa": ENTRA, "Otros conceptos": "#8d8d8d"}
COLOR_ACTIVOS = {"Efectivo e inversiones": "#1f4e8c", "Cuentas por cobrar": ENTRA, "Inventarios": "#6aa5d8",
                 "Otros activos circulantes": "#a9cbe8", "Activos de largo plazo": "#8d8d8d"}
COLOR_FUENTES = {"Pasivo de corto plazo": "#e8833a", "Pasivo de largo plazo": "#f0a868", "Capital contable": ENTRA,
                 "Participaciones redimibles y otros": "#8d8d8d"}


def _ficha(para_que, limites):
    """Recuadro fijo de cada análisis: para qué sirve y qué no puede decir."""
    st.markdown(f"**Para qué sirve.** {para_que}")
    st.caption(f"**Lo que no puede decir.** {limites}")


def _vertical(m, o):
    _ficha("Expresa cada partida como porcentaje de una base (ventas en el estado de resultados, activo total en el balance). "
           "Permite comparar empresas o épocas de distinto tamaño y ver cómo se reparte cada dólar.",
           "No dice si la estructura es buena o mala por sí sola; hay que compararla con otra época u otra empresa.")
    resultados = metricas.vertical_resultados(m).loc[o.fecha_ini:o.fecha_fin]
    anual = resultados[resultados.index.month == 12]
    if anual.empty:
        st.write("El periodo elegido no incluye ningún cierre de año.")
        return
    anual = anual.copy()
    anual.index = anual.index.year.astype(str)
    figura = go.Figure()
    for columna in anual.columns:
        figura.add_bar(x=anual.index, y=anual[columna], name=columna, marker_color=COLOR_RESULTADOS[columna])
    figura.update_layout(barmode="relative")
    figura.update_yaxes(tickformat=".0%", title="Porcentaje de las ventas")
    figura.update_traces(hovertemplate="%{y:.1%}")
    estilo(figura, "Cómo se reparte cada dólar vendido (año completo, 12 meses)")
    st.plotly_chart(figura)
    primero, ultimo = anual.iloc[0], anual.iloc[-1]
    rentables = anual[anual["Utilidad operativa"] > 0]
    primera_ganancia = f" La operación dejó ganancia por primera vez en {rentables.index[0]}." \
        if not rentables.empty and rentables.index[0] != anual.index[0] else ""
    st.info(
        f"Entre {anual.index[0]} y {anual.index[-1]}, el costo de ventas pasó de {primero['Costo de ventas']:.0%} a "
        f"{ultimo['Costo de ventas']:.0%} de las ventas, ventas y administración de {primero['Ventas y administración']:.0%} a "
        f"{ultimo['Ventas y administración']:.0%}, y la utilidad operativa de {primero['Utilidad operativa']:.0%} a "
        f"{ultimo['Utilidad operativa']:.0%}.{primera_ganancia}")

    activo, fuentes = metricas.vertical_balance(m)
    activo, fuentes = activo.loc[o.fecha_ini:o.fecha_fin], fuentes.loc[o.fecha_ini:o.fecha_fin]
    if activo.empty or fuentes.empty:
        st.write("No hay datos de balance en el periodo elegido.")
        return
    cierre = st.select_slider("Trimestre del balance", options=[f"{f:%Y-%m}" for f in activo.index],
                              value=f"{activo.index[-1]:%Y-%m}", key="vertical_balance")
    fecha = pd.Timestamp(f"{cierre}-01") + pd.offsets.MonthEnd(0)
    c1, c2 = st.columns(2)
    for columna, datos, titulo, color in ((c1, activo, "En qué se tiene el dinero (activos)", COLOR_ACTIVOS),
                                          (c2, fuentes, "De dónde viene el dinero (pasivo y capital)", COLOR_FUENTES)):
        fila = datos.loc[fecha]
        barra = px.bar(x=fila.values, y=fila.index, orientation="h", color=fila.index, color_discrete_map=color)
        barra.update_xaxes(tickformat=".0%", title="Porcentaje del activo total")
        barra.update_yaxes(title="")
        barra.update_layout(showlegend=False)
        barra.update_traces(hovertemplate="%{x:.1%}")
        estilo(barra, titulo, altura=330)
        columna.plotly_chart(barra)
    st.caption("Cada barra es un porcentaje del activo total. Las participaciones redimibles son una partida pequeña que "
               "no forma parte ni del pasivo ni del capital contable.")


def _horizontal(m, o):
    _ficha("Compara cada partida con ella misma a lo largo del tiempo, usando un año base igual a 100. "
           "Sirve para ver qué crece más rápido que qué.",
           "No explica por qué cambió algo, y un índice se dispara cuando la base es muy pequeña.")
    anios = sorted({f.year for f in m.df.index if f.month == 12 and o.fecha_ini.year <= f.year <= o.fecha_fin.year})
    if len(anios) < 2:
        st.write("El periodo elegido necesita al menos dos cierres de año. Amplíalo en la barra lateral.")
        return
    base = st.selectbox("Año base (= 100)", anios[:-1], index=min(2, len(anios) - 2), key="anio_base")
    indice = metricas.indice_base(m, base)
    if indice.empty:
        st.write("No hay datos para ese año base.")
        return
    figura = go.Figure()
    colores = [ENTRA, tinta(), SALE, "#f6c344", "#8d8d8d"]
    for color, columna in zip(colores, indice.columns):
        figura.add_scatter(x=indice.index, y=indice[columna], name=columna, mode="lines+markers",
                           line=dict(color=color))
    figura.update_yaxes(type="log", title=f"Índice (año {base} = 100), escala logarítmica")
    figura.update_xaxes(title="Cierre del año", dtick=1)
    figura.update_traces(hovertemplate="%{y:,.0f}")
    estilo(figura, f"Cuántas veces creció cada partida desde {base}")
    st.plotly_chart(figura)
    ultimo = indice.dropna(how="all").iloc[-1]
    if pd.notna(ultimo.get("Ventas")) and pd.notna(ultimo.get("Activo total")):
        veces_v, veces_a = ultimo["Ventas"] / 100, ultimo["Activo total"] / 100
        lectura = "las ventas crecieron más que los activos: se usó cada dólar de activos de forma más intensa" \
            if veces_v > veces_a else "los activos crecieron más que las ventas: hay más capacidad instalada que ventas que la usen"
        st.info(f"Desde {base} hasta {indice.index[-1]}, las ventas se multiplicaron por {veces_v:,.1f} y los activos por "
                f"{veces_a:,.1f}: {lectura}.")


def _liquidez(m, o):
    _ficha("Mide si la empresa puede pagar lo que vence pronto (liquidez) y qué tanto depende de deuda (apalancamiento).",
           "Una liquidez alta no garantiza buena gestión (puede ser dinero ocioso), y los datos de deuda de Tesla tienen huecos en varios trimestres.")
    r = metricas.liquidez_y_deuda(m).loc[o.fecha_ini:o.fecha_fin]
    if r["razon_circulante"].dropna().empty:
        st.write("No hay datos de balance en el periodo elegido. Amplía el periodo en la barra lateral.")
        return
    c1, c2 = st.columns(2)
    liq = r[["razon_circulante", "prueba_acida"]].rename(columns={"razon_circulante": "Razón circulante",
                                                                  "prueba_acida": "Prueba ácida"})
    f1 = px.line(liq, color_discrete_sequence=[ENTRA, "#6aa5d8"])
    f1.add_hline(y=1, line_dash="dash", line_color=tinta())
    f1.update_xaxes(title=""); f1.update_yaxes(title="Veces")
    f1.update_layout(legend_title_text="")
    estilo(f1, "Liquidez: ¿alcanza para pagar el corto plazo?", altura=380)
    c1.plotly_chart(f1)
    apal = r[["pasivo_sobre_activo"]].rename(columns={"pasivo_sobre_activo": "Pasivo / activo"})
    f2 = px.line(apal, color_discrete_sequence=[SALE])
    f2.update_yaxes(tickformat=".0%", title=""); f2.update_xaxes(title="")
    f2.update_layout(legend_title_text="")
    estilo(f2, "Apalancamiento: ¿qué parte del activo se debe?", altura=380)
    c2.plotly_chart(f2)
    with st.expander("Qué significan la razón circulante y la prueba ácida, y para qué sirven", expanded=not o.experto):
        st.markdown(
            "**Razón circulante** = activo circulante ÷ pasivo circulante.\n\n"
            "Compara lo que la empresa tiene y se convierte en efectivo en menos de un año (efectivo, cobranzas, inventarios) "
            "con lo que debe pagar en ese mismo plazo. Un 1.5 significa: por cada dólar que vence pronto, hay 1.5 dólares disponibles.\n\n"
            "**Prueba ácida** = (activo circulante − inventarios) ÷ pasivo circulante.\n\n"
            "Es la versión más exigente: no cuenta los inventarios, porque vender coches o baterías toma tiempo y puede hacerse "
            "con descuento. Responde a «si las ventas se detuvieran, ¿alcanzaría con efectivo y cobranzas?».\n\n"
            "**Cómo leerlas**\n"
            "- Por debajo de 1: lo que vence pronto es mayor que lo que hay para pagarlo. Es una señal de alerta, pero no una quiebra segura: "
            "muchas empresas con ventas estables y crédito fácil operan así.\n"
            "- Cerca de 1 a 2: holgura normal en muchas industrias; el valor «sano» depende del sector.\n"
            "- Muy alta: hay margen de seguridad, aunque puede significar dinero parado que no se invierte.\n"
            "- La distancia entre las dos líneas muestra cuánto del colchón depende de inventarios. Si se separan, "
            "la liquidez se apoya cada vez más en mercancía por vender.\n\n"
            "**Para qué sirven.** Para prestamistas y proveedores, son la primera revisión de si una empresa aguantará los próximos meses. "
            "Para quien analiza, ayudan a ver si el crecimiento se está financiando con holgura o con apuros.")
    ultimo = r.dropna(subset=["razon_circulante"]).iloc[-1]
    fecha = r.dropna(subset=["razon_circulante"]).index[-1]
    st.caption("La línea punteada marca 1: por debajo, los activos que se convierten pronto en efectivo no alcanzan "
               "para cubrir lo que vence en el corto plazo.")
    st.info(f"Al cierre de {m.df.loc[fecha, 'periodo']}, por cada dólar que Tesla debe en el corto plazo tiene "
            f"{ultimo['razon_circulante']:.2f} dólares en activos que se convierten pronto en efectivo "
            f"({ultimo['prueba_acida']:.2f} sin contar inventarios). Su pasivo total es {ultimo['pasivo_sobre_activo']:.0%} del activo.")
    serie = r["razon_circulante"].dropna()
    minimo, f_min = serie.min(), serie.idxmin()
    por_debajo = (serie < 1).sum()
    if por_debajo == 0:
        st.write(f"En el periodo elegido la razón circulante nunca bajó de 1; su punto más bajo fue {minimo:.2f} "
                 f"({m.df.loc[f_min, 'periodo']}).")
    else:
        st.write(f"En {por_debajo} de {len(serie)} trimestres del periodo elegido la razón circulante estuvo por debajo de 1; "
                 f"su punto más bajo fue {minimo:.2f} ({m.df.loc[f_min, 'periodo']}).")
    dependencia = ultimo["razon_circulante"] - ultimo["prueba_acida"]
    st.write(f"Los inventarios aportan {dependencia:.2f} de los {ultimo['razon_circulante']:.2f} de la razón circulante: "
             + ("la mayor parte de la liquidez no depende de ellos." if dependencia < ultimo["prueba_acida"]
                else "buena parte de la liquidez depende de vender inventario."))
    if o.experto:
        st.dataframe(r.round(3))
    else:
        st.caption("En modo experto se muestra la tabla completa con deuda neta, deuda sobre capital y cobertura de intereses.")


def _dupont(m, o):
    _ficha("Descompone el ROE en tres piezas: cuánto gana por dólar vendido (margen neto), cuánto vende por dólar de activos "
           "(rotación) y cuánto se apoya en financiamiento ajeno (multiplicador de capital). Dice de dónde viene un cambio.",
           "Es una identidad contable: señala qué pieza cambió, no por qué cambió.")
    fechas = [f for f in m.eficiencia["roe"].dropna().index if f >= o.fecha_ini and f <= o.fecha_fin]
    etiquetas = [f"{f:%Y-%m}" for f in fechas]
    if len(etiquetas) < 2:
        st.write("Elige un periodo más largo en la barra lateral.")
        return
    c1, c2 = st.columns(2)
    inicio = c1.selectbox("Desde", etiquetas, index=max(0, len(etiquetas) - 17), key="dupont_ini")
    fin = c2.selectbox("Hasta", etiquetas, index=len(etiquetas) - 1, key="dupont_fin")
    f_ini = pd.Timestamp(f"{inicio}-01") + pd.offsets.MonthEnd(0)
    f_fin = pd.Timestamp(f"{fin}-01") + pd.offsets.MonthEnd(0)
    if f_ini >= f_fin:
        st.write("La fecha inicial debe ser anterior a la final.")
        return
    r = metricas.dupont_atribucion(m, f_ini, f_fin)
    if r is None:
        st.warning("Con ROE negativo o sin dato en alguna de las fechas no se puede repartir el cambio entre los factores.")
        return
    aporte = r["aporte"] * 100
    figura = go.Figure(go.Bar(x=aporte.index, y=aporte.values, marker_color=[ENTRA if v >= 0 else SALE for v in aporte.values]))
    figura.update_yaxes(title="Puntos de ROE")
    figura.update_traces(hovertemplate="%{y:+.1f} puntos")
    estilo(figura, f"De dónde viene el cambio del ROE: de {r['roe_ini']:.1%} a {r['roe_fin']:.1%}", altura=380)
    st.plotly_chart(figura)
    mayor = aporte.abs().idxmax()
    st.info(f"El ROE cambió {r['cambio'] * 100:+.1f} puntos. La pieza que más pesó fue «{mayor}» ({aporte[mayor]:+.1f} puntos).")
    tabla = pd.DataFrame({"Al inicio": r["factores_ini"], "Al final": r["factores_fin"]})
    tabla.loc["ROE"] = [r["roe_ini"], r["roe_fin"]]
    texto = tabla.copy().astype(object)
    for fila in ("Margen neto", "ROE"):
        texto.loc[fila] = [f"{v:.1%}" for v in tabla.loc[fila]]
    for fila in ("Rotación de activos", "Multiplicador de capital"):
        texto.loc[fila] = [f"{v:.2f} veces" for v in tabla.loc[fila]]
    st.dataframe(texto)
    st.caption("Azul: la pieza sumó al ROE. Naranja: lo restó. El reparto entre piezas es proporcional al cambio de cada una en logaritmos y suma exactamente el cambio del ROE.")


def _capital_trabajo(m, o):
    _ficha("El capital de trabajo (activo circulante menos pasivo circulante) es el colchón para operar día a día. "
           "El ciclo operativo suma cuántos días tarda un auto en venderse y cuántos tarda en cobrarse.",
           "No incluye lo que tarda Tesla en pagar a sus proveedores, porque la base de datos no trae cuentas por pagar; "
           "por eso no se calcula el ciclo de conversión de efectivo completo.")
    r = metricas.capital_de_trabajo(m).loc[o.fecha_ini:o.fecha_fin]
    if r["ciclo_operativo"].dropna().empty:
        st.write("No hay datos suficientes en el periodo elegido. Amplía el periodo en la barra lateral.")
        return
    figura = go.Figure()
    figura.add_scatter(x=r.index, y=r["dias_inventario"], name="Días de inventario", mode="lines", line=dict(color=ENTRA))
    figura.add_scatter(x=r.index, y=r["dias_cobro"], name="Días de cobro", mode="lines", line=dict(color=SALE))
    figura.add_scatter(x=r.index, y=r["ciclo_operativo"], name="Ciclo operativo (suma)", mode="lines",
                       line=dict(color=tinta(), dash="dash"))
    figura.update_yaxes(title="Días")
    sombrear_etapas(figura, con_texto=False)
    figura.update_xaxes(range=[o.fecha_ini, o.fecha_fin])
    estilo(figura, "Cuántos días tarda el dinero en volver a la caja")
    st.plotly_chart(figura)
    ultimo = r.dropna(subset=["ciclo_operativo"]).iloc[-1]
    st.info(f"En el último trimestre del periodo, un auto o una pieza tarda en promedio {ultimo['dias_inventario']:.0f} días "
            f"en venderse y {ultimo['dias_cobro']:.0f} días en cobrarse: un ciclo operativo de {ultimo['ciclo_operativo']:.0f} días. "
            f"El capital de trabajo es de {ultimo['capital_trabajo'] / 1000:,.1f} mil M (mil millones de dólares).")


ANALISIS = {
    "Vertical: ¿cómo se reparte?": _vertical,
    "Horizontal: ¿qué creció más?": _horizontal,
    "Liquidez y deuda": _liquidez,
    "DuPont: ¿de dónde viene el ROE?": _dupont,
    "Capital de trabajo": _capital_trabajo,
}


def mostrar(m, o):
    """Pestañas con cada análisis financiero, su explicación y su lectura sobre Tesla."""
    st.header("5. Los análisis financieros, uno por uno")
    st.write("Los analistas usan un puñado de herramientas clásicas. Cada pestaña muestra una, para qué sirve, "
             "qué dice sobre Tesla y qué no puede decir. El periodo de la barra lateral se respeta en todas.")
    pestañas = st.tabs(list(ANALISIS))
    for pestaña, funcion in zip(pestañas, ANALISIS.values()):
        with pestaña:
            funcion(m, o)
