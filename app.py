"""App de Streamlit: Tesla en cifras, su historia a través de los estados financieros."""
from pathlib import Path

import streamlit as st

import metricas
from capitulos import analisis, escala, financiamiento, historia, inicio, laboratorio, entorno, modelo, negocio, pares, riesgos, resumen, valuacion, mercado
from capitulos.comun import Opciones

RUTA_CSV = Path(__file__).parent / "data" / "estados_financieros_trimestrales.csv"

CAPITULOS = {
    "Inicio": inicio,
    "Resumen ejecutivo": resumen,
    "1. La historia": historia,
    "2. Cómo cambió el modelo de negocio": modelo,
    "3. Entorno externo y estructura del sector": entorno,
    "4. Negocio hoy, competencia y riesgos": negocio,
    "5. Cómo se financió el crecimiento": financiamiento,
    "6. Economías de escala": escala,
    "7. Los análisis financieros": analisis,
    "8. Tesla frente a sus pares": pares,
    "9. Matriz de riesgos": riesgos,
    "10. Valuación y escenarios": valuacion,
    "11. Mercado por rama": mercado,
    "Laboratorio": laboratorio,
}

st.set_page_config(page_title="Tesla en cifras", page_icon="📊", layout="wide")


@st.cache_data
def cargar_metricas():
    """Lee el CSV y calcula todas las métricas una sola vez."""
    return metricas.calcular(metricas.cargar_datos(RUTA_CSV))


m = cargar_metricas()
periodos = m.df["periodo"].tolist()

with st.sidebar:
    capitulo = st.radio("Capítulo", list(CAPITULOS))
    st.divider()
    st.header("Opciones")
    inicio_p, fin_p = st.select_slider(
        "Periodo a analizar", options=periodos, value=(periodos[0], periodos[-1]),
        help="Por defecto se muestra todo el historial desde la salida a bolsa (2010).")
    usar_ttm = st.checkbox("Suavizar con los últimos 12 meses", value=True,
                           help="Suma los últimos cuatro trimestres para evitar los altibajos de cada temporada.")
    experto = st.checkbox("Modo experto", value=False,
                          help="Muestra nombres técnicos, fórmulas y el puente DuPont.")

opciones = Opciones(
    fecha_ini=m.df.index[periodos.index(inicio_p)], fecha_fin=m.df.index[periodos.index(fin_p)],
    usar_ttm=usar_ttm, experto=experto, tabla=metricas.tabla_metricas(m, usar_ttm))

CAPITULOS[capitulo].mostrar(m, opciones)

st.divider()
with st.expander("Limitaciones de los datos"):
    st.markdown(
        "- Tesla combina varios negocios; la mayor parte de la app la compara con su propia historia y solo el capítulo 8 la pone junto a otras empresas.\n"
        "- Los datos de 2010 y principios de 2011 son parciales; la deuda total tiene huecos en varios años.\n"
        "- El EBITDA usa solo la depreciación de propiedades, planta y equipo, por lo que es conservador.\n"
        "- Las cifras por segmento (automotriz, energía) no están disponibles en esta versión.\n"
        "- Fuente: reportes 10-Q y 10-K ante la SEC. El cuarto trimestre se calcula como el año completo "
        "menos los tres primeros trimestres.")
