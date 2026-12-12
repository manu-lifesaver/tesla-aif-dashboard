"""App de Streamlit: análisis automático de los estados financieros de Tesla (TSLA)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import metricas

RUTA_CSV = Path(__file__).parent / "data" / "estados_financieros_trimestrales.csv"

# clave: (nombre sencillo, nombre técnico, formato, fórmula)
CATALOGO = {
    "ingresos_yoy": ("Cuánto crecen las ventas frente al mismo trimestre del año pasado",
                     "Crecimiento de ingresos YoY", "pct",
                     "Ingresos t / Ingresos del mismo periodo del año anterior − 1"),
    "ingresos_qoq": ("Cuánto crecen las ventas frente al trimestre anterior",
                     "Crecimiento de ingresos QoQ", "pct",
                     "Ingresos t / Ingresos t−1 − 1"),
    "utilidad_operativa_yoy": ("Cuánto crece la ganancia de operar el negocio frente al año pasado",
                               "Crecimiento de utilidad operativa YoY", "pct",
                               "Utilidad operativa t / mismo periodo del año anterior − 1 (solo con base positiva)"),
    "margen_bruto": ("Ganancia por cada dólar vendido, antes de gastos",
                     "Margen bruto", "pct", "(Ingresos − Costo de ventas) / Ingresos"),
    "margen_operativo": ("Ganancia por cada dólar vendido, después de gastos de operación",
                         "Margen operativo", "pct", "Utilidad operativa / Ingresos"),
    "margen_ebitda": ("Ganancia operativa antes de depreciación, por cada dólar vendido",
                      "Margen EBITDA", "pct",
                      "(Utilidad operativa + Depreciación de propiedades, planta y equipo) / Ingresos"),
    "margen_neto": ("Lo que queda al accionista por cada dólar vendido",
                    "Margen neto", "pct", "Utilidad neta / Ingresos"),
    "gasto_vya_pct_ingresos": ("Cuánto gasta en ventas y administración por cada dólar vendido",
                               "Gastos de venta y administración (% de ingresos)", "pct",
                               "Gastos de venta y administración / Ingresos"),
    "rotacion_activos": ("Ventas generadas por cada dólar de activos",
                         "Rotación de activos", "veces", "Ingresos TTM / Activo total promedio"),
    "roa": ("Ganancia por cada dólar de activos", "ROA", "pct",
            "Utilidad neta TTM / Activo total promedio"),
    "roe": ("Rendimiento para el accionista", "ROE", "pct",
            "Utilidad neta TTM / Capital contable promedio"),
    "multiplicador_capital": ("Cuánto se apoya en financiamiento ajeno (veces)",
                              "Multiplicador de capital", "veces",
                              "Activo total promedio / Capital contable promedio"),
    "dias_inventario": ("Días que tarda en venderse el inventario",
                        "Días de inventario", "dias", "365 / (Costo de ventas TTM / Inventario promedio)"),
    "dias_cobro": ("Días que tarda en cobrar a sus clientes",
                   "Días de cobro", "dias", "365 / (Ingresos TTM / Cuentas por cobrar promedio)"),
    "margen_fcf": ("Efectivo libre por cada dólar vendido",
                   "Margen de flujo libre (FCF)", "pct", "(Flujo operativo − Capex) / Ingresos"),
    "conversion_caja": ("Efectivo operativo por cada dólar de ganancia neta",
                        "Conversión de caja", "veces",
                        "Flujo operativo / Utilidad neta (solo con utilidad neta positiva)"),
    "capex_ingresos": ("Cuánto invierte en capacidad por cada dólar vendido",
                       "Capex / Ingresos", "pct", "Compras de activo fijo / Ingresos"),
    "id_ingresos": ("Cuánto invierte en investigación y desarrollo por cada dólar vendido",
                    "I+D / Ingresos", "pct", "Gasto de I+D / Ingresos"),
    "sbc_ingresos": ("Cuánto paga en acciones a sus empleados por cada dólar vendido",
                     "Compensación en acciones / Ingresos", "pct",
                     "Compensación basada en acciones / Ingresos"),
}

st.set_page_config(page_title="Tesla en cifras", page_icon="📊", layout="wide")


@st.cache_data
def cargar_metricas():
    return metricas.calcular(metricas.cargar_datos(RUTA_CSV))


def nombre(clave, experto):
    sencillo, tecnico, _, _ = CATALOGO[clave]
    return tecnico if experto else sencillo


def texto_pct(valor, con_signo=False):
    if pd.isna(valor):
        return "n.d."
    return f"{valor:+.1%}" if con_signo else f"{valor:.1%}"


def texto_miles_de_millones(valor, con_signo=False):
    if pd.isna(valor):
        return "n.d."
    formato = "{:+,.1f}" if con_signo else "{:,.1f}"
    return formato.format(valor / 1000) + " mil millones USD"


def delta_puntos(ahora, antes):
    if pd.isna(ahora) or pd.isna(antes):
        return None
    return f"{(ahora - antes) * 100:+.1f} puntos"


def formato_eje(figura, formato, eje):
    if formato == "pct":
        (figura.update_xaxes if eje == "x" else figura.update_yaxes)(tickformat=".0%")


m = cargar_metricas()
periodos = m.df["periodo"].tolist()

# ---------------------------------------------------------------- barra lateral
with st.sidebar:
    st.header("Qué quieres ver")
    inicio, fin = st.select_slider(
        "Periodo a analizar", options=periodos, value=(periodos[0], periodos[-1]),
        help="Por defecto se muestra todo el historial desde la salida a bolsa (2010).")
    usar_ttm = st.checkbox(
        "Suavizar con los últimos 12 meses", value=True,
        help="Suma los últimos cuatro trimestres para evitar los altibajos de cada temporada.")
    experto = st.checkbox(
        "Modo experto", value=False,
        help="Muestra nombres técnicos, fórmulas, tablas completas y el puente DuPont.")

fecha_ini = m.df.index[periodos.index(inicio)]
fecha_fin = m.df.index[periodos.index(fin)]
tabla = metricas.tabla_metricas(m, usar_ttm)
recorte = tabla.loc[fecha_ini:fecha_fin]

# ---------------------------------------------------------------- encabezado
st.title("¿Cómo le va a Tesla? Sus estados financieros, explicados")
st.caption(
    f"Datos públicos de la SEC (reportes 10-Q y 10-K) · Último trimestre disponible: {periodos[-1]} · "
    "Es un análisis descriptivo: no es una recomendación de compra o venta.")

# ---------------------------------------------------------------- hallazgos
st.subheader(f"Lo más importante al cierre de {fin}")
encontrados = metricas.hallazgos(m, fecha_fin)
if m.df.index.get_loc(fecha_fin) < 4:
    st.info("Con este periodo no hay suficiente historia: se necesitan cuatro trimestres previos.")
elif not encontrados:
    st.info("En este trimestre no se cumple ninguna de las reglas automáticas.")
for codigo, frase in encontrados:
    st.info(f"**{codigo}** · {frase}" if experto else frase)

# ---------------------------------------------------------------- cifras clave
posicion = m.df.index.get_loc(fecha_fin)
previa = m.df.index[posicion - 4] if posicion >= 4 else None


def antes(tabla_, columna):
    return tabla_.loc[previa, columna] if previa is not None else float("nan")


ingresos_ahora = m.ttm.loc[fecha_fin, "ingresos_totales"]
ingresos_antes = antes(m.ttm, "ingresos_totales")
fcf_ahora = m.caja_ttm.loc[fecha_fin, "fcf"]
fcf_antes = antes(m.caja_ttm, "fcf")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Ventas de los últimos 12 meses", texto_miles_de_millones(ingresos_ahora),
            texto_pct(ingresos_ahora / ingresos_antes - 1, True) + " vs. un año antes"
            if pd.notna(ingresos_antes) and ingresos_antes > 0 else None)
col2.metric("Margen operativo (12 meses)", texto_pct(m.rent_ttm.loc[fecha_fin, "margen_operativo"]),
            delta_puntos(m.rent_ttm.loc[fecha_fin, "margen_operativo"], antes(m.rent_ttm, "margen_operativo")))
col3.metric("Efectivo libre (12 meses)", texto_miles_de_millones(fcf_ahora),
            texto_miles_de_millones(fcf_ahora - fcf_antes, True) if pd.notna(fcf_antes) else None)
col4.metric("Rendimiento para el accionista (ROE)", texto_pct(m.eficiencia.loc[fecha_fin, "roe"]),
            delta_puntos(m.eficiencia.loc[fecha_fin, "roe"], antes(m.eficiencia, "roe")))

# ---------------------------------------------------------------- histograma
st.divider()
st.subheader("¿Qué tan habitual es cada valor?" if not experto else "Distribución de una métrica")
clave_hist = st.selectbox("Elige qué medir", list(CATALOGO), index=0,
                          format_func=lambda k: nombre(k, experto), key="metrica_histograma")
formato_hist = CATALOGO[clave_hist][2]
datos_hist = recorte[[clave_hist]].dropna()
huecos = len(recorte) - len(datos_hist)
if huecos:
    st.warning(f"En {huecos} de {len(recorte)} trimestres del periodo elegido no hay dato para esta métrica "
               "(por ejemplo, años con pérdidas o sin información en la fuente).")
if datos_hist.empty:
    st.write("No hay datos para esta métrica en el periodo elegido.")
else:
    figura = px.histogram(datos_hist, x=clave_hist, nbins=20,
                          labels={clave_hist: nombre(clave_hist, experto)},
                          title="Cuántos trimestres caen en cada rango")
    formato_eje(figura, formato_hist, "x")
    figura.update_layout(yaxis_title="Número de trimestres", showlegend=False)
    st.plotly_chart(figura)

    st.subheader("¿Cómo ha cambiado con el tiempo?" if not experto else "Evolución temporal")
    linea = px.line(datos_hist.reset_index(), x="fecha_fin", y=clave_hist,
                    labels={clave_hist: nombre(clave_hist, experto), "fecha_fin": "Cierre del trimestre"})
    formato_eje(linea, formato_hist, "y")
    st.plotly_chart(linea)

# ---------------------------------------------------------------- dispersión
st.divider()
st.subheader("¿Se relacionan dos medidas?" if not experto else "Dispersión entre dos métricas")
c_x, c_y = st.columns(2)
claves = list(CATALOGO)
clave_x = c_x.selectbox("Eje horizontal", claves, index=claves.index("capex_ingresos"),
                        format_func=lambda k: nombre(k, experto), key="eje_x")
clave_y = c_y.selectbox("Eje vertical", claves, index=claves.index("margen_fcf"),
                        format_func=lambda k: nombre(k, experto), key="eje_y")
datos_disp = recorte[[clave_x, clave_y]].dropna().reset_index()
if datos_disp.empty or clave_x == clave_y:
    st.write("Elige dos medidas distintas que tengan datos en el periodo seleccionado.")
else:
    datos_disp["periodo"] = datos_disp["fecha_fin"].map(m.df["periodo"])
    datos_disp["año"] = datos_disp["fecha_fin"].dt.year
    figura = px.scatter(datos_disp, x=clave_x, y=clave_y, color="año", hover_name="periodo",
                        labels={clave_x: nombre(clave_x, experto), clave_y: nombre(clave_y, experto)},
                        title="Cada punto es un trimestre")
    formato_eje(figura, CATALOGO[clave_x][2], "x")
    formato_eje(figura, CATALOGO[clave_y][2], "y")
    st.plotly_chart(figura)
    st.caption(f"{len(datos_disp)} de {len(recorte)} trimestres tienen dato en las dos medidas.")

# ---------------------------------------------------------------- modo experto
if experto:
    st.divider()
    st.header("Modo experto")

    st.subheader("Fórmulas")
    st.dataframe(pd.DataFrame(
        [(clave, tecnico, formula) for clave, (_, tecnico, _, formula) in CATALOGO.items()],
        columns=["Columna", "Métrica", "Fórmula"]), hide_index=True)
    st.caption("TTM: suma de los últimos cuatro trimestres. Saldos de balance: promedio entre el cierre actual "
               "y el de hace cuatro trimestres. Si una métrica no se puede calcular, queda vacía.")

    st.subheader("Puente DuPont (últimos 12 meses)")
    dupont = pd.DataFrame({
        "margen_neto": m.rent_ttm["margen_neto"],
        "rotacion_activos": m.eficiencia["rotacion_activos"],
        "multiplicador_capital": m.eficiencia["multiplicador_capital"],
        "roe": m.eficiencia["roe"],
    }).loc[fecha_ini:fecha_fin].dropna()
    st.dataframe(dupont.round(4))
    st.caption("ROE = margen neto × rotación de activos × multiplicador de capital.")

    st.subheader("Todas las métricas del periodo")
    st.dataframe(recorte.round(4))

# ---------------------------------------------------------------- limitaciones
st.divider()
with st.expander("Limitaciones de los datos"):
    st.markdown(
        "- Tesla combina varios negocios, así que esta versión la compara **con su propia historia**, no con otras empresas.\n"
        "- Los datos de 2010 y principios de 2011 son parciales; la deuda total tiene huecos en varios años.\n"
        "- El EBITDA usa solo la depreciación de propiedades, planta y equipo, por lo que es conservador.\n"
        "- Las cifras por segmento (automotriz, energía) no están disponibles en esta versión.\n"
        "- Fuente: reportes 10-Q y 10-K ante la SEC. El cuarto trimestre se calcula como el año completo "
        "menos los tres primeros trimestres.")
