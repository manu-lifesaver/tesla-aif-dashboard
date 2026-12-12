"""Resumen ejecutivo: la historia completa en una página, con cifras calculadas por la propia app."""
import numpy as np
import pandas as pd
import streamlit as st

import pares
import resumen
import valuacion
from capitulos.comun import enlace as _enlace
from catalogo import texto_mil_m, texto_pct


@st.cache_data
def _estados():
    return pd.read_csv(valuacion.RUTA_ESTADOS)


def _cifras(m):
    return resumen.cifras(m, _estados(), valuacion.cargar_precio(), valuacion.cargar_acciones(), pares.cargar_pares())


def _conclusiones(c):
    """Frases que dependen de las cifras: no afirman nada que los datos no sostengan."""
    frases = []
    if c["fcf_acum"] > 0 and c["etapas"].iloc[:2]["flujo_operativo"].sum() <= 0:
        relacion = "es pequeño frente a su inversión" if c["fcf_12m"] < c["capex_12m"] else "cubre su inversión"
        frases.append(f"Tesla pasó de financiarse desde fuera a generar efectivo con la operación; el flujo libre de los últimos "
                      f"12 meses ({texto_mil_m(c['fcf_12m'])} USD) {relacion} (capex de {texto_mil_m(c['capex_12m'])} USD).")
    if c["margen_hoy"] < c["margen_max"]:
        frases.append(f"El margen operativo está en {texto_pct(c['margen_hoy'])}, por debajo de su máximo de {texto_pct(c['margen_max'])}.")
    else:
        frases.append(f"El margen operativo está en {texto_pct(c['margen_hoy'])}, en su máximo histórico.")
    v = c["valuacion"]
    if v:
        compara = "más" if v["requerido"] > v["crec_ref"] else "menos"
        frases.append(f"Con los supuestos de referencia, la cotización exige un crecimiento de ventas de {texto_pct(v['requerido'])} al año, "
                      f"{compara} que la variación observada en {v['anio_ref']} ({texto_pct(v['crec_ref'], True)}); el análisis solo muestra qué supuestos implica.")
    frases.append("Las apuestas nuevas (autonomía, robots, energía) se miden en el capítulo 11 con sus propios mercados; las cifras financieras "
                  "de la SEC no las separan por segmento.")
    return frases


def _fechas(c):
    """Fecha de corte de cada fuente, para que se vea qué tan actual es cada cifra."""
    partes = [f"Estados financieros al cierre de {c['periodo']}"]
    if c["valuacion"]:
        partes.append(f"precio al {c['valuacion']['fecha']:%d/%m/%Y}")
    if c["pares"]:
        partes.append(f"pares, año {next(iter(c['pares'].values()))['anio']}")
    partes.append("mercado: datos de 2025 y 2026 según cada fuente")
    return "Cifras de este resumen: " + "; ".join(partes) + ". Los textos de los capítulos 3, 9 y 11 son de la fecha de redacción."


def mostrar(m, o):
    """Resumen en seis bloques: historia, financiamiento, escala, comparativo, riesgos y valuación."""
    c = _cifras(m)
    st.header("Resumen ejecutivo")
    st.write("Una página con lo esencial de los once capítulos. Cada cifra se calcula con los datos de la app, así que se "
             "mantiene al día cuando se actualizan.")
    st.caption("Análisis descriptivo y educativo: no es una recomendación de compra ni de venta.")

    a, b, d = st.columns(3)
    a.metric(f"Ventas, últimos 12 meses ({c['periodo']})", texto_mil_m(c["ventas_12m"]) + " USD")
    b.metric("Margen operativo hoy", texto_pct(c["margen_hoy"]),
             f"{(c['margen_hoy'] - c['margen_max']) * 100:+.1f} puntos frente a su máximo", delta_color="off",
             help=f"Máximo de su historia en los últimos 12 meses: {texto_pct(c['margen_max'])} al cierre de "
                  f"{c['fecha_margen_max']:%m/%Y}.")
    v = c["valuacion"]
    d.metric("Precio / utilidad", f"{v['mult']['precio_utilidad']:,.0f} veces" if v else "sin precio",
             help="Capitalización de mercado entre la utilidad neta de los últimos 12 meses.")

    et = c["etapas"]
    temprano = et.iloc[:2]
    st.subheader("1. Qué pasó: de probar la idea a competir con presión")
    st.write(
        f"Las ventas pasaron de casi nada en 2010 a **{texto_mil_m(c['ventas_12m'])} USD** en los últimos 12 meses "
        f"(crecimiento anual compuesto de {texto_pct(c['cagr'])} entre {c['anio_i']} y {c['anio_f']}, partiendo de una base muy "
        f"pequeña). La historia tiene cinco etapas: probar la idea, pasar del lujo al volumen, la producción masiva, la escala "
        f"global y, desde 2024, una etapa de presión con apuestas nuevas (autonomía, robots y energía). Los capítulos 1 y 2 "
        f"cuentan cómo cambió el modelo de negocio en cada una.")

    st.subheader("2. Cómo se pagó el crecimiento")
    st.write(
        f"En las dos primeras etapas la operación no generó efectivo: el flujo operativo sumó {texto_mil_m(temprano['flujo_operativo'].sum())} USD "
        f"frente a {texto_mil_m(temprano['capex'].sum())} USD de inversión en activos, así que el crecimiento tuvo que financiarse "
        f"fuera de la operación. Desde la etapa 3 la operación empezó a cubrir la inversión: en la etapa 4 el flujo "
        f"operativo fue {et.iloc[3]['cobertura_capex']:.1f} veces el capex. Con todo el historial, el flujo operativo acumulado "
        f"es de {texto_mil_m(c['feo_acum'])} USD, el capex de {texto_mil_m(c['capex_acum'])} USD y el flujo libre de "
        f"{texto_mil_m(c['fcf_acum'])} USD (capítulo 5).")

    st.subheader("3. Economías de escala, y su límite")
    st.write(
        f"Con más volumen, los gastos por dólar vendido bajaron y el margen operativo de 12 meses llegó a "
        f"{texto_pct(c['margen_max'])} (cierre de {c['fecha_margen_max']:%m/%Y}). Hoy está en {texto_pct(c['margen_hoy'])}: "
        f"la escala ayuda, pero no protege el margen cuando bajan los precios o el crecimiento (capítulos 6 y 7).")

    st.subheader("4. Frente a sus pares")
    p = c["pares"]
    if p:
        nombres = {"margen_operativo": "margen operativo", "margen_neto": "margen neto", "flujo_ventas": "flujo operativo sobre ventas"}
        frases = [f"{nombres[k]}: puesto {x['puesto']} de {x['de']} ({texto_pct(x['valor'])})" for k, x in p.items()]
        anio = next(iter(p.values()))["anio"]
        st.write(f"Entre Tesla, GM, Ford, Rivian y Lucid, en {anio} Tesla quedó así, contando de la razón más alta a la más baja: "
                 + "; ".join(frases) + ". Es una comparación con empresas de modelos distintos (GM y Ford tienen financieras; Rivian y "
                 "Lucid son jóvenes), así que se lee como contexto (capítulo 8).")
    else:
        st.info("Falta `data/pares_anuales.csv`: ejecuta `python actualizar_pares.py` para ver este bloque.")

    st.subheader("5. Qué podría salir mal")
    top = c["riesgos_top"]
    st.write(f"De los {c['riesgos_total']} riesgos analizados, {c['riesgos_presentes']} ya están presentes. Los de mayor puntaje "
             "(impacto por probabilidad) son:")
    for r in top:
        st.markdown(f"- **{r['titulo']}** ({r['factor']}). Indicador a vigilar: {r['indicador']}")
    st.caption("Capítulos 3 y 9. La probabilidad es un criterio del análisis, no una estadística.")

    st.subheader("6. Qué exige la cotización")
    if v:
        s = resumen.SUPUESTOS
        st.write(
            f"Con el precio de cierre del {v['fecha']:%d/%m/%Y} ({v['precio']:,.2f} USD), la capitalización es de "
            f"{v['mult']['capitalizacion'] / 1000:,.0f} mil M USD: {v['mult']['precio_ventas']:,.1f} veces las ventas y "
            f"{v['mult']['precio_utilidad']:,.0f} veces la utilidad de 12 meses. Para que hoy valga eso con un margen neto de "
            f"{s['margen_neto']:.0%}, un múltiplo de {s['per']} veces la utilidad, un horizonte de {s['anios']} años y una tasa de "
            f"descuento de {s['tasa']:.0%}, las ventas tendrían que crecer **{texto_pct(v['requerido'])} al año**. En {v['anio_ref']} "
            f"las ventas variaron {texto_pct(v['crec_ref'], True)} y el margen neto fue {texto_pct(v['margen_ref'])}. "
            "Son supuestos para pensar, no un pronóstico (capítulo 10).")
    else:
        st.info("Falta el precio: ejecuta `python actualizar_precio.py` para ver este bloque.")

    st.subheader("7. Dónde juega Tesla")
    st.write("Parte de Tesla donde hay un dato medible (cada base es distinta, no se comparan entre sí): "
             + "; ".join(f"{n.lower()} {x:.1f}% ({anio})" for n, x, anio in c["cuotas"]) + " (capítulo 11).")

    st.subheader("Conclusiones")
    st.caption("Se redactan según las cifras de arriba: si los datos cambian, cambian también las frases.")
    st.markdown("\n".join(f"- {frase}" for frase in _conclusiones(c)))
    st.caption(_fechas(c))
    with st.expander("Qué sigue y qué limita este análisis"):
        st.markdown(
            "- Los datos financieros son trimestrales de la SEC; las cifras por segmento no están disponibles en esta versión.\n"
            "- Parte de las fuentes del entorno y del mercado es prensa especializada; conviene sustituirla por documentos de las empresas.\n"
            "- La cotización se actualiza cada día hábil con un flujo automático; las acciones en circulación, cada trimestre.\n"
            "- Siguientes pasos: despliegue público, revisión en móvil y seguimiento trimestral de los indicadores de riesgo.")
        if o.experto:
            st.caption("Cálculos: `resumen.py` reutiliza `metricas.py`, `pares.py`, `riesgos.py`, `valuacion.py` y `mercado.py`.")
