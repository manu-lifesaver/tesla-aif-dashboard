"""Capítulo 5: economías de escala."""
import plotly.express as px
import streamlit as st

import metricas
from capitulos.comun import ESCALA_TEMPERATURA, estilo, estrella
from catalogo import CATALOGO, formato_eje, nombre, panel_lectura, resumen_metrica

# Qué tan directa es cada medida como prueba de economías de escala, y por qué
EVIDENCIA = {
    "gasto_vya_pct_ingresos": ("Evidencia directa",
                               "Ventas y administración son en buena parte gastos fijos: si las ventas crecen, pesan menos por dólar vendido."),
    "id_ingresos": ("Evidencia directa",
                    "Investigación y desarrollo se paga una vez y sirve para todas las unidades vendidas; por eso baja cuando se vende más."),
    "margen_operativo": ("Resultado combinado",
                         "Junta el costo de producir y los gastos fijos: es la medida que más se acerca a «cada dólar vendido cuesta menos»."),
    "margen_bruto": ("Evidencia ambigua",
                     "Refleja el costo de producir, pero también los precios y la mezcla de modelos: si Tesla baja precios, puede no subir aunque produzca más barato."),
    "rotacion_activos": ("Eficiencia, no costo",
                         "Mide cuánto se usan las fábricas, no cuánto cuesta producir. Cae cuando se abren plantas nuevas aunque haya escala."),
}
OPCIONES = list(EVIDENCIA)


def mostrar(m, o):
    """Relación entre el tamaño de las ventas y los márgenes o gastos por dólar vendido."""
    st.header("5. Economías de escala: ¿qué dicen los datos?")
    st.write(
        "Hay economía de escala cuando, al vender más, cada dólar vendido cuesta menos producirlo o "
        "administrarlo: los gastos fijos se reparten entre más unidades. En los estados financieros se "
        "busca comparando el tamaño de las ventas con los márgenes y con los gastos por dólar vendido.")
    st.caption("Las cinco medidas de este capítulo no pesan igual como prueba: unas muestran el efecto de forma directa "
               "y otras dependen de otros factores. Debajo de cada gráfica se indica cuál es el caso.")

    datos = metricas.escala(m).loc[o.fecha_ini:o.fecha_fin]
    clave = st.selectbox("Qué comparar con el tamaño de las ventas", OPCIONES,
                         format_func=lambda k: nombre(k, o.experto), key="escala_y")
    tipo, razon = EVIDENCIA[clave]
    st.markdown(f"**Tipo de evidencia: {tipo}.** {razon}")
    graficable = datos[["ingresos_ttm", clave]].dropna().reset_index()
    graficable["año"] = graficable["fecha_fin"].dt.year
    if graficable.empty:
        st.write("No hay datos para esta métrica en el periodo elegido.")
        return
    figura = px.scatter(graficable, x="ingresos_ttm", y=clave, color="año", log_x=True, color_continuous_scale=ESCALA_TEMPERATURA,
                        labels={"ingresos_ttm": "Ventas de 12 meses (millones USD, escala logarítmica)",
                                clave: nombre(clave, o.experto)})
    formato_eje(figura, CATALOGO[clave][2], "y")
    ultimo = graficable.iloc[-1]
    estrella(figura, ultimo["ingresos_ttm"], ultimo[clave])
    figura.update_xaxes(tickvals=[100, 1000, 10000, 100000], ticktext=["100 M", "1 mil M", "10 mil M", "100 mil M"],
                        title="Ventas de 12 meses (USD, escala logarítmica)")
    figura.update_yaxes(title="")
    estilo(figura, "Cada punto es un trimestre; la estrella es el más reciente")
    figura.update_layout(hovermode="closest")
    st.plotly_chart(figura)
    panel_lectura(st, clave, resumen_metrica(datos[clave], m.df["periodo"]), o.experto)

    correlacion = graficable[["ingresos_ttm", clave]].corr(method="spearman").iloc[0, 1]
    sentido = "suben juntos" if correlacion > 0 else "se mueven en sentido contrario"
    st.info(
        f"En este periodo, el tamaño de las ventas y esta medida {sentido} "
        f"(correlación de rangos de {correlacion:+.2f}, entre −1 y +1). "
        "Que dos cosas se muevan juntas no demuestra que una cause la otra: ayuda a formular la pregunta, "
        "no a cerrarla.")
    st.caption("Los primeros años pesan mucho: con ventas pequeñas, cualquier gasto fijo se nota enorme. "
               "Además, las ventas de Tesla casi siempre crecieron con el paso del tiempo, así que «más grande» y «más reciente» "
               "van juntos: el color por año ayuda a distinguirlos, pero no los separa del todo.")

    if o.experto:
        st.subheader("Correlación de rangos con el tamaño de las ventas")
        corr = datos.corr(method="spearman")["ingresos_ttm"].drop("ingresos_ttm")
        corr.index = [nombre(k, True) for k in corr.index]
        st.dataframe(corr.round(2).rename("Spearman"))
        st.caption("Entre −1 y +1, dentro del periodo elegido. Mide si dos series suben juntas, no si una causa la otra.")

    anual = metricas.escala(m)
    anual = anual[anual.index.month == 12]
    anual.index = anual.index.year
    if {2013, 2022}.issubset(anual.index):
        a, b = anual.loc[2013], anual.loc[2022]
        st.subheader("Lo que muestran los datos")
        st.markdown(
            f"- Entre 2013 y 2022 las ventas de 12 meses pasaron de {a['ingresos_ttm'] / 1000:,.1f} a "
            f"{b['ingresos_ttm'] / 1000:,.1f} mil millones de dólares.\n"
            f"- Los gastos de venta y administración bajaron de {a['gasto_vya_pct_ingresos']:.1%} a "
            f"{b['gasto_vya_pct_ingresos']:.1%} de las ventas, y el margen operativo pasó de "
            f"{a['margen_operativo']:.1%} a {b['margen_operativo']:.1%}: ahí se ve la escala.\n"
            f"- El margen bruto, en cambio, se movió poco: pasó de {a['margen_bruto']:.1%} a {b['margen_bruto']:.1%}. "
            "Una lectura posible es que Tesla no se quedó con todo el ahorro de producir más, sino que "
            "bajó precios para vender más; los datos solos no lo demuestran, habría que contrastarlo con precios y entregas.")
        st.subheader("Lo que complica la historia")
        ultimo_anio = anual.index.max()
        if ultimo_anio > 2022:
            c = anual.loc[ultimo_anio]
            st.markdown(
                f"- Desde 2022 hasta el cierre de {ultimo_anio}, las ventas de 12 meses pasaron de "
                f"{b['ingresos_ttm'] / 1000:,.1f} a {c['ingresos_ttm'] / 1000:,.1f} mil millones, pero el margen operativo "
                f"pasó de {b['margen_operativo']:.1%} a {c['margen_operativo']:.1%}.\n"
                "- Si la escala fuera lo único que importa, vender más debería seguir mejorando el margen. No pasó así: "
                "los precios, la competencia y la mezcla de productos también pesan. La escala ayuda, pero no actúa sola.")
