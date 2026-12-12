"""Capítulo 3: entorno externo (PESTEL) y estructura del sector (cinco fuerzas de Porter)."""
import plotly.graph_objects as go
import streamlit as st

import entorno_sector
from capitulos.comun import ENTRA, SALE, enlace as _enlace, estilo

GRIS = "#8d8d8d"
ETIQUETA = {"Amenaza": ":red[Amenaza]", "Oportunidad": ":green[Oportunidad]", "Mixto": ":orange[Efecto mixto]"}
COLOR_EFECTO = {"Oportunidad": ENTRA, "Mixto": GRIS, "Amenaza": SALE}
COLOR_INTENSIDAD = {1: ENTRA, 2: GRIS, 3: SALE}


@st.cache_data
def _datos():
    return entorno_sector.cargar_entorno()


def _pestel(datos, experto):
    st.subheader("El entorno: qué pasa fuera de Tesla (PESTEL)")
    st.write("PESTEL ordena el entorno en seis factores: político, económico, social, tecnológico, ecológico y legal. "
             "Cada hecho se clasifica según cómo afecta a Tesla y qué tanto pesa; esa clasificación es un criterio "
             "del análisis, justificado con el texto y las fuentes.")
    nombres = [f["factor"] for f in datos["pestel"]]
    for pestaña, factor in zip(st.tabs(nombres), datos["pestel"]):
        with pestaña:
            st.caption(factor["pregunta"])
            for item in factor["items"]:
                with st.container(border=True):
                    st.markdown(f"**{item['titulo']}**  \n{ETIQUETA[item['efecto']]} · impacto {item['impacto'].lower()}")
                    st.write(item["texto"])
                    if experto:
                        st.caption("Fuentes: " + " · ".join(_enlace(u) for u in item["fuentes"]))
    filas = entorno_sector.resumen_pestel(datos)
    figura = go.Figure()
    for efecto in entorno_sector.EFECTOS:
        figura.add_bar(x=[f["factor"] for f in filas], y=[f[efecto] for f in filas], name=efecto,
                       marker_color=COLOR_EFECTO[efecto])
    figura.update_layout(barmode="stack")
    figura.update_yaxes(title="Hechos analizados", dtick=1)
    estilo(figura, altura=360)
    st.plotly_chart(figura)
    total = {e: sum(f[e] for f in filas) for e in entorno_sector.EFECTOS}
    st.write(f"**Balance:** de {sum(total.values())} hechos, {total['Amenaza']} son amenazas, "
             f"{total['Mixto']} tienen efecto mixto y {total['Oportunidad']} son oportunidades.")


def _porter(datos, experto):
    st.subheader("El sector: cinco fuerzas de Porter")
    st.write("Las cinco fuerzas miden cuánta presión recibe una empresa de su sector: rivales, proveedores, "
             "compradores, nuevos entrantes y sustitutos. Cuanto más alta la intensidad, menos margen deja al negocio.")
    niveles = entorno_sector.intensidades(datos)
    figura = go.Figure(go.Bar(
        y=list(niveles), x=list(niveles.values()), orientation="h",
        marker_color=[COLOR_INTENSIDAD[v] for v in niveles.values()],
        text=[f["intensidad"] for f in datos["porter"]], textposition="inside"))
    figura.update_xaxes(range=[0, 3], tickvals=[1, 2, 3], ticktext=list(entorno_sector.INTENSIDADES),
                        title="Intensidad de la presión")
    figura.update_yaxes(autorange="reversed")
    estilo(figura, altura=320)
    st.plotly_chart(figura)
    for fuerza in datos["porter"]:
        with st.expander(f"{fuerza['fuerza']}: intensidad {fuerza['intensidad'].lower()}"):
            st.write(fuerza["lectura"])
            for ev in fuerza["evidencias"]:
                st.markdown(f"- {ev['texto']}")
                if experto:
                    st.caption("Fuentes: " + " · ".join(_enlace(u) for u in ev["fuentes"]))
    altas = [n for n, v in niveles.items() if v == 3]
    st.write(f"**Presión más alta:** {', '.join(altas)}.")


def mostrar(m, o):
    """Capítulo de entorno externo y sector."""
    datos = _datos()
    st.header("3. Entorno externo y estructura del sector")
    st.write("Antes de mirar el negocio por dentro conviene ver el terreno donde juega: qué deciden los gobiernos, "
             "qué pasa con los costos y los compradores, y cuánta presión recibe Tesla de su sector.")
    _pestel(datos, o.experto)
    _porter(datos, o.experto)
    with st.expander("Fuentes del capítulo"):
        for url in entorno_sector.fuentes(datos):
            st.markdown(f"- {_enlace(url)}")
    st.info(f"Datos actualizados al {datos['actualizado']}. Es un análisis descriptivo, no una recomendación de "
            "compra ni de venta. Varias cifras provienen de prensa y firmas de investigación; están enlazadas en cada hecho.")
