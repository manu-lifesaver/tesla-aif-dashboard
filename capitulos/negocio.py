"""Capítulo 3: modelo de negocio, rivales por rama y riesgos (FODA con evidencia)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import negocio
from capitulos.comun import ENTRA, enlace as _enlace, estilo
from catalogo import texto_pct

GRIS = "#8d8d8d"
AZUL_ENERGIA = "#6aa5d8"
AZUL_AUTOS = "#1f4e8c"


@st.cache_data
def _datos():
    return negocio.cargar_negocio()


def _como_gana(datos):
    tabla = negocio.segmentos(datos)
    st.write("Tesla informa a la SEC dos segmentos: **Automotriz** y **Energía**. Dentro del automotriz van "
             "también los servicios (carga de pago, seguros, usados, refacciones) y el software FSD. "
             "Las otras ramas que hoy dominan la conversación (robotaxi, Optimus, chips) no tienen cifras propias.")
    c1, c2 = st.columns(2)
    figura = go.Figure()
    for segmento, color in (("Automotriz", AZUL_AUTOS), ("Energía", AZUL_ENERGIA)):
        fila = tabla[tabla["segmento"] == segmento]
        figura.add_bar(x=fila["anio"].astype(str), y=fila["ingresos"] / 1000, name=segmento, marker_color=color,
                       text=[f"{v / 1000:,.1f}" for v in fila["ingresos"]], textposition="outside")
    figura.update_layout(barmode="group")
    figura.update_yaxes(title="Mil millones de USD")
    figura.update_xaxes(title="")
    estilo(figura, "Ingresos por segmento", altura=380)
    c1.plotly_chart(figura)

    lineas = pd.DataFrame(datos["lineas_2025"]).sort_values("ingresos")
    figura = go.Figure(go.Bar(
        x=lineas["ingresos"] / 1000, y=lineas["linea"], orientation="h",
        marker_color=[AZUL_ENERGIA if s == "Energía" else AZUL_AUTOS for s in lineas["segmento"]],
        text=[f"{v / 1000:,.1f}" for v in lineas["ingresos"]], textposition="outside"))
    figura.update_xaxes(title="Mil millones de USD", range=[0, lineas["ingresos"].max() / 1000 * 1.18])
    figura.update_yaxes(title="")
    estilo(figura, "De dónde vinieron los ingresos de 2025", altura=380)
    c2.plotly_chart(figura)

    a25 = tabla[(tabla["anio"] == 2025)].set_index("segmento")
    a23 = tabla[(tabla["anio"] == 2023)].set_index("segmento")
    t1, t2, t3 = st.columns(3)
    t1.metric("Margen bruto automotriz 2025", texto_pct(a25.loc["Automotriz", "margen_bruto"]),
              f"{(a25.loc['Automotriz', 'margen_bruto'] - a23.loc['Automotriz', 'margen_bruto']) * 100:+.1f} pp vs 2023",
              delta_color="off")
    t2.metric("Margen bruto energía 2025", texto_pct(a25.loc["Energía", "margen_bruto"]),
              f"{(a25.loc['Energía', 'margen_bruto'] - a23.loc['Energía', 'margen_bruto']) * 100:+.1f} pp vs 2023",
              delta_color="off")
    peso = negocio.peso_en_utilidad_bruta(tabla, 2025)
    ventas = a25["ingresos"] / a25["ingresos"].sum()
    t3.metric("Energía: parte de la utilidad bruta", texto_pct(peso["Energía"]),
              f"con {texto_pct(ventas['Energía'])} de las ventas", delta_color="off")
    st.info(
        f"En 2025 la energía aportó {texto_pct(ventas['Energía'])} de las ventas pero {texto_pct(peso['Energía'])} "
        "de la utilidad bruta: cada dólar vendido en energía deja casi el doble que uno vendido en autos. "
        "Pesa menos de lo que aparece en los titulares, pero es el segmento que más crece y mejor margen tiene.")
    st.caption(f"Cifras del reporte anual (10-K) de 2025 · {_enlace(datos['segmentos_fuente'], 'tabla de segmentos')} · "
               f"{_enlace(datos['lineas_2025_fuente'], 'ingresos por línea')}. Las líneas están redondeadas. "
               "Margen bruto = utilidad bruta ÷ ingresos del segmento.")


def _grafica_comparativa(comparativo):
    datos = comparativo["datos"]
    colores = [ENTRA if d["nombre"] == "Tesla" else GRIS for d in datos]
    ordenados = sorted(zip(datos, colores), key=lambda p: p[0]["valor"])
    figura = go.Figure(go.Bar(
        x=[d["valor"] for d, _ in ordenados], y=[d["nombre"] for d, _ in ordenados], orientation="h",
        marker_color=[c for _, c in ordenados],
        text=[d.get("nota") or f"{d['valor']:,.0f}" if d["valor"] >= 100 else d.get("nota") or f"{d['valor']:,.1f}"
              for d, _ in ordenados], textposition="outside"))
    maximo = max(d["valor"] for d in datos)
    figura.update_xaxes(title=comparativo["unidad"].capitalize(), range=[0, maximo * 1.2])
    figura.update_yaxes(title="")
    estilo(figura, comparativo["titulo"] + " (Tesla en azul)", altura=300)
    return figura


def _ramas(datos):
    ramas = datos["ramas"]
    st.write("Tesla es hoy seis negocios con grados de madurez distintos. La tabla los ordena; elige una rama debajo para ver "
             "su estado, sus rivales y qué vigilar.")
    filas = ["| Rama | Madurez | ¿Aparece en sus estados financieros? | Rivales principales |", "|---|---|---|---|"]
    for r in ramas:
        filas.append(f"| {r['nombre']} | {r['madurez']} | {r['en_estados']} | {', '.join(v['nombre'] for v in r['rivales'])} |")
    st.markdown("\n".join(filas))
    st.caption("La «madurez» es una clasificación propia de esta app, no de Tesla: Madura = ya genera ingresos estables; "
               "En crecimiento = crece rápido sobre una base ya rentable; Etapa temprana = sin ingresos relevantes todavía; "
               "Apoyo interno = no se vende, habilita a las demás.")
    nombre = st.selectbox("Rama a revisar", [r["nombre"] for r in ramas], key="negocio_rama")
    r = next(x for x in ramas if x["nombre"] == nombre)
    st.subheader(r["nombre"])
    st.markdown(f"**Qué es.** {r['que_es']}")
    st.markdown(f"**Cómo gana dinero.** {r['como_gana']}")
    st.markdown("**Dónde está hoy**")
    for e in r["estado"]:
        st.markdown(f"- {e['texto']} ({_enlace(e['fuente'])})")
    st.markdown(f"**Qué conviene vigilar.** {r['vigilar']}")
    st.markdown("**Rivales**")
    for v in r["rivales"]:
        st.markdown(f"- **{v['nombre']}.** {v['dato']} ({_enlace(v['fuente'])})")
    comparativo = datos["comparativos"].get(r["clave"])
    if comparativo:
        st.plotly_chart(_grafica_comparativa(comparativo))
        nota = ("Cada barra viene de la fuente enlazada arriba. Para BYD la fuente dice «más de 60 GWh»: la barra marca 60 como mínimo."
                if r["clave"] == "energia" else "Cada barra viene de la fuente enlazada arriba; son ventas de coches 100% eléctricos, sin híbridos enchufables.")
        st.caption(nota)


def _indicadores(m, o):
    """Cuatro cifras de los estados financieros que respaldan o matizan los riesgos."""
    posicion = m.df.index.get_loc(o.fecha_fin)
    if posicion < 7:
        st.caption("Con este periodo no hay historia suficiente para calcular los indicadores a 12 meses.")
        return
    df = m.df
    ahora = df.iloc[posicion - 3:posicion + 1]
    antes = df.iloc[posicion - 7:posicion - 3]

    def razon(tabla, num, den):
        return tabla[num].sum() / tabla[den].sum()

    margen_a, margen_b = razon(ahora, "utilidad_operativa", "ingresos_totales"), razon(antes, "utilidad_operativa", "ingresos_totales")
    capex_a, capex_b = razon(ahora, "capex", "ingresos_totales"), razon(antes, "capex", "ingresos_totales")
    id_a, id_b = ahora["gastos_id"].sum(), antes["gastos_id"].sum()
    ultimo = df.iloc[posicion]
    st.markdown(f"**Qué dicen los estados financieros al cierre de {ultimo['periodo']}** (últimos 12 meses frente a los 12 anteriores)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Margen operativo", texto_pct(margen_a), f"{(margen_a - margen_b) * 100:+.1f} pp", delta_color="off",
              help="Utilidad operativa ÷ ventas. Resume la presión de autos, precios y gasto nuevo.")
    c2.metric("Inversión en capex / ventas", texto_pct(capex_a), f"{(capex_a - capex_b) * 100:+.1f} pp", delta_color="off",
              help="Dinero invertido en fábricas y equipo por dólar vendido: refleja el costo de las apuestas nuevas.")
    c3.metric("Gasto en I+D", f"{id_a / 1000:,.1f} mil M", f"{(id_a / id_b - 1) * 100:+.0f}%", delta_color="off",
              help="Investigación y desarrollo de los últimos 12 meses, sin ajustar por inflación.")
    c4.metric("Efectivo menos deuda", f"{(ultimo['efectivo_e_inversiones'] - ultimo['deuda_total']) / 1000:,.1f} mil M",
              help="Efectivo e inversiones menos deuda total. Si la deuda no se informó en el trimestre, se muestra n.d.")\
        if pd.notna(ultimo["deuda_total"]) else c4.metric("Efectivo menos deuda", "n.d.")


ESTADOS = {"En marcha": ":green[En marcha]", "Anunciado": ":orange[Anunciado]",
           "Propuesta del análisis": ":violet[Propuesta del análisis]"}


def _foda(datos, m, o):
    st.write("Una síntesis de lo que muestran los datos y las fuentes de las secciones anteriores. "
             "Cada punto lleva su evidencia y un enlace cuyo nombre indica quién publicó el dato (Tesla, la SEC o prensa especializada). "
             "Cada punto tiene un código (F1, D2, O3, A4...) que las estrategias de más abajo usan para indicar qué cruzan.")
    for fila in ("Fortalezas", "Oportunidades"):
        izquierda, derecha = st.columns(2)
        pares = ((izquierda, "Fortalezas", "Fortalezas (internas, a favor)"), (derecha, "Debilidades", "Debilidades (internas, en contra)")) \
            if fila == "Fortalezas" else \
            ((izquierda, "Oportunidades", "Oportunidades (externas, a favor)"), (derecha, "Amenazas", "Amenazas (externas, en contra)"))
        for columna, cuadrante, etiqueta in pares:
            with columna:
                with st.container(border=True):
                    st.markdown(f"**{etiqueta}**")
                    prefijo = negocio.PREFIJOS[cuadrante]
                    for i, p in enumerate(datos["foda"][cuadrante], start=1):
                        st.markdown(f"- **{prefijo}{i} · {p['punto']}.** {p['evidencia']} ({_enlace(p['fuente'])})")
    st.caption("El FODA simple no pondera ni dice qué hacer: es el insumo de la matriz de estrategias que sigue.")
    _estrategias(datos)
    _indicadores(m, o)


def _estrategias(datos):
    """FODA ampliado (matriz TOWS): estrategias que cruzan un cuadrante interno con uno externo."""
    puntos = negocio.foda_con_ids(datos)
    st.subheader("FODA ampliado: estrategias cruzadas")
    st.write("Cruzar los cuadrantes convierte el diagnóstico en opciones de acción. Cada estrategia combina al menos un punto interno "
             "(fortaleza o debilidad) con uno externo (oportunidad o amenaza) y dice qué vigilar para saber si funciona.")
    with st.expander("Cómo leer la matriz"):
        for clave, (nombre, a, b, idea) in negocio.TIPOS.items():
            st.markdown(f"- **{nombre} ({clave}):** {a} × {b}. {idea}")
        st.markdown("«Max» significa maximizar (aprovechar) y «Min» minimizar (reducir). La primera palabra corresponde al factor interno; "
                    "la segunda, al externo.")
    st.caption("Estado: **En marcha** y **Anunciado** llevan la evidencia y su fuente; **Propuesta del análisis** es una opción lógica que "
               "esta app plantea a partir de los datos, no un plan declarado por Tesla. Nada de esto es una recomendación de compra o venta.")
    for fila in (("FO", "DO"), ("FA", "DA")):
        for columna, clave in zip(st.columns(2), fila):
            nombre, a, b, idea = negocio.TIPOS[clave]
            with columna:
                with st.container(border=True):
                    st.markdown(f"**{nombre} · {clave}** ({a} × {b})")
                    lista = datos["estrategias"][clave]
                    for i, e in enumerate(lista):
                        codigos = " + ".join(f"{c} {puntos[c]['punto']}" for c in e["combina"])
                        st.markdown(f"**{e['titulo']}**")
                        st.caption(f"Combina: {codigos}")
                        st.write(e["descripcion"])
                        linea = f"Estado: {ESTADOS[e['estado']]}"
                        if "evidencia" in e:
                            linea += f" · {e['evidencia']} ({_enlace(e['fuente'])})"
                        st.markdown(linea)
                        st.markdown(f"*Qué vigilar:* {e['vigilar']}")
                        if i < len(lista) - 1:
                            st.divider()


def mostrar(m, o):
    """Capítulo de negocio: cómo gana dinero, ramas y rivales, y riesgos."""
    st.header("3. Negocio hoy, competencia y riesgos")
    st.write(
        "Antes de los números conviene saber qué hace la empresa. Tesla ya no es solo una fabricante de coches: "
        "reúne seis negocios, de los cuales dos generan casi todos los ingresos y cuatro son apuestas en distintas etapas. "
        "Este capítulo ordena esas ramas, a quién enfrenta en cada una y qué puede salir mal.")
    st.caption(f"Datos cualitativos revisados el {_datos()['actualizado']}. Cada dato enlaza a su fuente; "
               "donde fue posible se prefirió a Tesla o a la SEC. No es una recomendación de compra o venta.")
    datos = _datos()
    pestañas = st.tabs(["Cómo gana dinero", "Seis ramas y sus rivales", "Riesgos y FODA"])
    with pestañas[0]:
        _como_gana(datos)
    with pestañas[1]:
        _ramas(datos)
    with pestañas[2]:
        _foda(datos, m, o)
