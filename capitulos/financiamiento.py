"""Capítulo 4: cómo las ventas y la deuda financiaron el crecimiento."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import metricas
from capitulos.comun import ENTRA, SALE, estilo, sombrear_etapas, tinta


def mostrar(m, o):
    """Flujo operativo contra capex y cuánto de la inversión pagó la propia operación."""
    st.header("4. Cómo se financió el crecimiento")
    st.write(
        "Crecer cuesta dinero: fábricas, máquinas y baterías. La pregunta es de dónde salió. "
        "Si el efectivo que genera la operación alcanza para pagar las inversiones, la empresa "
        "se financia sola. Si no, necesita capital o deuda.")

    acumulado = f"Acumulado desde {m.df.loc[o.fecha_ini, 'periodo']}"
    vista = st.radio("Qué ver", ["Cada 12 meses", acumulado], horizontal=True, key="vista_financiamiento")
    tabla = metricas.financiamiento(m, o.fecha_ini, o.fecha_fin).dropna(subset=["feo_ttm", "capex_ttm"]) / 1000
    figura = go.Figure()
    if vista == "Cada 12 meses":
        figura.add_bar(x=tabla.index, y=tabla["feo_ttm"], name="Efectivo que genera la operación", marker_color=ENTRA)
        figura.add_bar(x=tabla.index, y=-tabla["capex_ttm"], name="Inversión en capacidad (capex, en negativo)", marker_color=SALE)
        figura.add_scatter(x=tabla.index, y=tabla["fcf_ttm"], name="Efectivo libre", mode="lines",
                           line=dict(color=tinta(), width=2))
        figura.update_layout(barmode="relative")
        titulo = "Lo que genera y lo que invierte Tesla, cada 12 meses"
    else:
        figura.add_scatter(x=tabla.index, y=tabla["feo_acum"], name="Efectivo operativo acumulado", mode="lines",
                           line=dict(color=ENTRA, width=2))
        figura.add_scatter(x=tabla.index, y=tabla["capex_acum"], name="Capex acumulado", mode="lines",
                           line=dict(color=SALE, width=2))
        figura.add_scatter(x=tabla.index, y=tabla["fcf_acum"], name="Efectivo libre acumulado", mode="lines",
                           line=dict(color=tinta(), width=2))
        titulo = "Lo acumulado en el periodo: cuándo la operación alcanzó a la inversión"
    figura.update_yaxes(title="Miles de millones de USD")
    figura.update_xaxes(title="Cierre del trimestre")
    figura.update_traces(hovertemplate="%{y:,.1f} mil millones USD")
    sombrear_etapas(figura)
    figura.update_xaxes(range=[o.fecha_ini, o.fecha_fin])
    estilo(figura, titulo)
    st.plotly_chart(figura)

    st.subheader("¿Cuánto de la inversión pagó la propia operación?")
    resumen = metricas.resumen_por_etapa(m, o.fecha_ini, o.fecha_fin)
    insuficientes = [n for n in resumen.index if not resumen.loc[n, "cobertura_capex"] >= 1]
    if len(resumen) > 1 and insuficientes and insuficientes[-1] != resumen.index[-1]:
        st.success(
            f"**En una frase:** hasta la etapa «{insuficientes[-1][3:]}» la operación no alcanzó a pagar el "
            "crecimiento y hubo que financiarlo desde fuera (accionistas, deuda o efectivo previo). "
            "Después, la propia operación pagó la inversión y todavía sobró efectivo.")

    barras = go.Figure()
    barras.add_bar(x=resumen.index, y=resumen["flujo_operativo"] / 1000, name="Efectivo que generó la operación", marker_color=ENTRA)
    barras.add_bar(x=resumen.index, y=resumen["capex"] / 1000, name="Inversión en capacidad (capex)", marker_color=SALE)
    barras.update_yaxes(title="Miles de millones de USD acumulados en la etapa")
    barras.update_layout(barmode="group")
    barras.update_traces(hovertemplate="%{y:,.1f} mil M")
    estilo(barras, "En cada etapa: ¿lo que generó la operación alcanzó para lo que se invirtió?")
    st.plotly_chart(barras)

    for nombre_etapa, fila in resumen.iterrows():
        feo, capex = fila["flujo_operativo"] / 1000, fila["capex"] / 1000
        if feo <= 0:
            texto = (f"la operación consumió {abs(feo):,.1f} mil M en vez de generarlos y se invirtieron {capex:,.1f} mil M. "
                     "Todo se pagó con capital de accionistas, deuda o efectivo previo.")
        elif fila["cobertura_capex"] < 1:
            texto = (f"la operación generó {feo:,.1f} mil M y se invirtieron {capex:,.1f} mil M: cubrió "
                     f"{fila['cobertura_capex']:.0%} de la inversión. Faltaron {capex - feo:,.1f} mil M, pagados con "
                     "capital, deuda o efectivo previo.")
        else:
            texto = (f"la operación generó {feo:,.1f} mil M y se invirtieron {capex:,.1f} mil M: pagó toda la "
                     f"inversión y sobraron {feo - capex:,.1f} mil M.")
        st.markdown(f"- **{nombre_etapa[3:]}:** {texto}")
    st.caption("mil M = mil millones de dólares. Cifras acumuladas por etapa; las de 2010 son parciales.")

    if o.experto:
        cobertura = resumen[["flujo_operativo", "capex", "flujo_libre", "cobertura_capex"]].copy()
        cobertura.columns = ["Efectivo operativo", "Capex", "Efectivo libre", "Operación / capex"]
        texto_tabla = cobertura.copy()
        for columna in ["Efectivo operativo", "Capex", "Efectivo libre"]:
            texto_tabla[columna] = cobertura[columna].map(lambda v: f"{v:,.0f}")
        texto_tabla["Operación / capex"] = cobertura["Operación / capex"].map(
            lambda v: "n.a." if pd.isna(v) else f"{v:.2f}")
        st.dataframe(texto_tabla)
        st.caption("Millones de USD. Operación / capex = cobertura: menor a 1, la operación no alcanzó; n.a., consumió caja.")

    total = metricas.financiamiento(m, o.fecha_ini, o.fecha_fin).iloc[-1]
    st.info(
        f"Entre {m.df.loc[o.fecha_ini, 'periodo']} y {m.df.loc[o.fecha_fin, 'periodo']} Tesla generó {total['feo_acum'] / 1000:,.1f} mil millones de dólares con su operación y "
        f"destinó {total['capex_acum'] / 1000:,.1f} mil millones a capex; la diferencia acumulada es "
        f"{total['fcf_acum'] / 1000:,.1f} mil millones. Las cifras de 2010 son parciales.")

    if o.experto:
        st.subheader("Tabla completa")
        st.dataframe(metricas.financiamiento(m, o.fecha_ini, o.fecha_fin).round(2))
