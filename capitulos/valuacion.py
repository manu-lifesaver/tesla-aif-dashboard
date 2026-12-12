"""Capítulo 10: valuación descriptiva y escenarios con supuestos explícitos."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import valuacion
from capitulos.comun import ENTRA, ESCALA_TEMPERATURA, estilo

ESCENARIOS = {"Cauto": (0.05, 0.06, 20), "Intermedio": (0.15, 0.10, 30), "Optimista": (0.25, 0.14, 40)}
MARGENES = [0.04, 0.08, 0.12, 0.16]
PERS = [20, 30, 40, 50]


@st.cache_data
def _estados():
    return pd.read_csv(valuacion.RUTA_ESTADOS)


def _pct(x):
    return "sin dato" if not np.isfinite(x) else f"{x:.1%}"


def _veces(x):
    return "no aplica" if not np.isfinite(x) else f"{x:,.1f} veces"


def _foto(precio, acciones, c, mult):
    ultimo = precio.iloc[-1]
    st.subheader("Qué dice la cotización")
    a, b, c3 = st.columns(3)
    a.metric(f"Precio al {ultimo['fecha']:%d/%m/%Y}", f"{ultimo['cierre']:,.2f} USD")
    b.metric("Capitalización de mercado", f"{mult['capitalizacion'] / 1000:,.0f} mil M USD",
             help=f"{acciones['acciones_millones']:,.0f} millones de acciones al {acciones['fecha']} ({acciones['reporte']}).")
    c3.metric("Valor de empresa", f"{mult['valor_empresa'] / 1000:,.0f} mil M USD",
              help="Capitalización más deuda menos efectivo e inversiones del último balance.")
    d, e, f = st.columns(3)
    d.metric("Precio / ventas", _veces(mult["precio_ventas"]), help="Ventas de los últimos 12 meses.")
    e.metric("Precio / utilidad", _veces(mult["precio_utilidad"]), help="Utilidad neta de los últimos 12 meses.")
    f.metric("Precio / flujo libre", _veces(mult["precio_flujo_libre"]),
             help="Flujo operativo menos capex de los últimos 12 meses.")
    st.caption(f"Cifras financieras al cierre de {c['periodo']}. «No aplica» significa que el denominador no es positivo.")
    figura = go.Figure(go.Scatter(x=precio["fecha"], y=precio["cierre"], mode="lines", line={"color": ENTRA, "width": 2}))
    figura.update_yaxes(title="Cierre diario (USD, ajustado por splits)")
    estilo(figura, altura=340)
    st.plotly_chart(figura)


def _exigencia(cap, c, tasa, anios):
    st.subheader("Qué tendría que pasar para justificar el precio")
    st.write(f"Si dentro de {anios} años el mercado pagara cierto múltiplo de la utilidad y Tesla tuviera cierto margen neto, "
             f"¿cuánto tendrían que crecer las ventas cada año para que hoy la acción valiera lo que cuesta, "
             f"descontando a {tasa:.0%} anual?")
    z = [[valuacion.crecimiento_requerido(cap, c["ventas"], m, p, tasa, anios) for p in PERS] for m in MARGENES]
    texto = [[_pct(v) for v in fila] for fila in z]
    figura = go.Figure(go.Heatmap(z=z, x=[f"{p} veces" for p in PERS], y=[f"{m:.0%}" for m in MARGENES], text=texto,
                                  texttemplate="%{text}", colorscale=ESCALA_TEMPERATURA, showscale=False))
    figura.update_xaxes(title="Múltiplo precio / utilidad que pagaría el mercado")
    figura.update_yaxes(title="Margen neto de Tesla")
    estilo(figura, altura=340)
    st.plotly_chart(figura)
    historia = valuacion.historia_anual(_estados()).tail(5)
    tabla = pd.DataFrame({"Año": historia["anio"], "Ventas (mil M USD)": (historia["ingresos_totales"] / 1000).round(1),
                          "Crecimiento": historia["crecimiento"].map(_pct), "Margen neto": historia["margen_neto"].map(_pct)})
    st.write("**Para comparar, lo que Tesla hizo en los últimos años:**")
    st.dataframe(tabla, hide_index=True)
    return historia


def _escenarios(cap, c, tasa, anios):
    st.subheader("Tres escenarios con tus propios supuestos")
    st.caption("Los valores iniciales son ilustrativos, no pronósticos. Cámbialos para ver qué pasa.")
    filas, supuestos = [], {}
    columnas = st.columns(3)
    for col, (nombre, (g0, m0, p0)) in zip(columnas, ESCENARIOS.items()):
        with col:
            st.markdown(f"**{nombre}**")
            g = st.number_input("Crecimiento anual de ventas (%)", -10.0, 60.0, g0 * 100, 1.0, key=f"g_{nombre}") / 100
            m = st.number_input("Margen neto (%)", 1.0, 30.0, m0 * 100, 0.5, key=f"m_{nombre}") / 100
            p = st.number_input("Múltiplo precio / utilidad", 5.0, 80.0, float(p0), 1.0, key=f"p_{nombre}")
        r = valuacion.escenario(cap, c["ventas"], g, m, p, tasa, anios)
        supuestos[nombre] = (g, m, p, r)
        filas.append({"Escenario": nombre, "Capitalización futura (mil M USD)": f"{r['capitalizacion_futura'] / 1000:,.0f}",
                      "Valor de hoy (mil M USD)": f"{r['valor_hoy'] / 1000:,.0f}",
                      "Frente a la cotización": f"{r['frente_a_cotizacion']:+.0%}",
                      "Rendimiento anual implícito": _pct(r["rendimiento_anual"])})
    st.dataframe(pd.DataFrame(filas), hide_index=True)
    return supuestos


def mostrar(m, o):
    """Foto de la cotización, exigencia implícita y escenarios editables."""
    st.header("10. Valuación y escenarios")
    st.write("Este capítulo no dice si la acción está cara o barata para ti. Muestra **qué está pagando el mercado hoy** y "
             "**qué tendría que ocurrir** para que ese precio se justifique, con supuestos que se ven y se pueden cambiar.")
    precio, acciones = valuacion.cargar_precio(), valuacion.cargar_acciones()
    if precio is None or acciones is None or precio.empty:
        st.info("Todavía no se descargó la cotización. Ejecuta `python actualizar_precio.py` y vuelve a abrir la app.")
        return
    c = valuacion.cifras_sec(_estados())
    mult = valuacion.multiplos(precio["cierre"].iloc[-1], acciones["acciones_millones"], c)
    _foto(precio, acciones, c, mult)
    a, b = st.columns(2)
    anios = int(a.slider("Años a proyectar", 3, 10, 5))
    tasa = b.slider("Tasa de descuento anual", 0.06, 0.15, 0.10, 0.01, format="%.2f")
    historia = _exigencia(mult["capitalizacion"], c, tasa, anios)
    supuestos = _escenarios(mult["capitalizacion"], c, tasa, anios)
    g_i, m_i, p_i, _ = supuestos["Intermedio"]
    exigido = valuacion.crecimiento_requerido(mult["capitalizacion"], c["ventas"], m_i, p_i, tasa, anios)
    ultimo = historia.iloc[-1]
    st.subheader("Lectura descriptiva")
    st.write(f"Con el margen neto ({m_i:.1%}) y el múltiplo ({p_i:.0f} veces) del escenario intermedio, las ventas tendrían que "
             f"crecer **{_pct(exigido)} al año durante {anios} años** para que el precio de hoy se justifique con una tasa de "
             f"{tasa:.0%}. En {int(ultimo['anio'])} las ventas variaron {_pct(ultimo['crecimiento'])} y el margen neto fue de "
             f"{_pct(ultimo['margen_neto'])}. La brecha entre lo exigido y lo logrado es lo que el mercado está apostando "
             "a que cambie: nuevos negocios (robotaxi, energía, robótica) o márgenes mayores.")
    with st.expander("Cómo se calcula"):
        st.markdown("- Capitalización futura = ventas de hoy × (1 + crecimiento)^años × margen neto × múltiplo.\n"
                    "- Valor de hoy = capitalización futura ÷ (1 + tasa)^años.\n"
                    "- Crecimiento requerido: el que iguala el valor de hoy con la capitalización actual (fórmula exacta).\n"
                    "- Se ignoran dilución, deuda futura y dividendos; es una simplificación para ver órdenes de magnitud.")
    st.info("Análisis descriptivo con supuestos ilustrativos. No es una recomendación de compra ni de venta, ni un "
            "pronóstico. Precio: datos públicos de mercado; cifras financieras y acciones: SEC (EDGAR).")
