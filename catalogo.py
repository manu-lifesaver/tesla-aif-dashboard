"""Nombres, fórmulas y formatos de las métricas, y funciones de texto para la app."""
import pandas as pd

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


def texto_mil_m(valor, con_signo=False):
    """Cifra corta en miles de millones (mil M), para que no se recorte en las tarjetas."""
    if pd.isna(valor):
        return "n.d."
    return ("{:+,.1f}" if con_signo else "{:,.1f}").format(valor / 1000) + " mil M"


def delta_puntos(ahora, antes):
    if pd.isna(ahora) or pd.isna(antes):
        return None
    return f"{(ahora - antes) * 100:+.1f} puntos"


def formato_eje(figura, formato, eje):
    if formato == "pct":
        (figura.update_xaxes if eje == "x" else figura.update_yaxes)(tickformat=".0%")




# Cómo leer cada métrica: (qué significa un valor alto, qué conviene mirar)
LECTURA = {
    "ingresos_yoy": ("La empresa vende mucho más que hace un año.", "Con ventas pequeñas, crecer 300% es fácil; pesa más en etapas maduras."),
    "ingresos_qoq": ("Las ventas subieron frente al trimestre anterior.", "Mezcla crecimiento con temporada: casi siempre el cuarto trimestre vende más."),
    "utilidad_operativa_yoy": ("La ganancia de operar creció más que el año pasado.", "No se calcula si la base fue pérdida; un salto grande suele venir de partir de una base mínima."),
    "margen_bruto": ("Cada dólar vendido deja mucho después de pagar producirlo.", "Un margen bajo puede ser una decisión (bajar precios para vender más) o un problema de costos."),
    "margen_operativo": ("Después de todos los gastos de operar, queda una buena parte de cada venta.", "Es el mejor termómetro del negocio antes de intereses e impuestos."),
    "margen_ebitda": ("Mucha ganancia operativa antes de depreciar la maquinaria.", "Ignora lo que cuesta reponer fábricas, que en Tesla es grande."),
    "margen_neto": ("Después de todo (intereses, impuestos), queda mucho para el accionista.", "Puede subir o bajar por conceptos que no son del negocio, como impuestos."),
    "gasto_vya_pct_ingresos": ("Se gasta mucho en vender y administrar por cada dólar vendido.", "Que baje con el tiempo es señal de economía de escala."),
    "rotacion_activos": ("Cada dólar de activos genera muchas ventas: se usan bien las fábricas.", "Tesla construye mucha capacidad antes de usarla, así que cae cuando abre fábricas nuevas."),
    "roa": ("La empresa gana mucho por cada dólar de activos.", "Se compara mejor con su propia historia que con otras industrias."),
    "roe": ("Los accionistas obtienen mucho rendimiento por su capital.", "Un ROE alto puede venir de deuda; el puente DuPont separa margen, rotación y apalancamiento."),
    "multiplicador_capital": ("Los activos se financian más con deuda y pasivos que con capital propio.", "Más apalancamiento amplifica ganancias, pero también riesgos."),
    "dias_inventario": ("Los autos o piezas tardan mucho en venderse.", "Cuando sube mucho, hay inventario acumulado o menor demanda."),
    "dias_cobro": ("Se tarda mucho en cobrar lo vendido.", "En Tesla es corto porque la mayoría de los clientes paga al recibir el auto."),
    "margen_fcf": ("De cada dólar vendido queda mucho efectivo libre después de invertir.", "Puede ser negativo en etapas de expansión fuerte, y eso no siempre es malo."),
    "conversion_caja": ("La ganancia contable se convierte en efectivo real, y más.", "Mayor que 1 es habitual en empresas con mucha depreciación. No se calcula con pérdidas."),
    "capex_ingresos": ("Se reinvierte una parte grande de las ventas en capacidad.", "Un valor alto prepara crecimiento futuro, pero presiona el efectivo libre."),
    "id_ingresos": ("Se destina mucho a investigación y desarrollo por dólar vendido.", "Baja mecánicamente cuando las ventas crecen más rápido que el gasto."),
    "sbc_ingresos": ("Se paga una parte importante de la compensación en acciones.", "No sale de caja, pero diluye a los accionistas actuales."),
}


def formatear(valor, formato):
    """Texto de un valor según el formato de su métrica (pct, veces o dias)."""
    if pd.isna(valor):
        return "n.d."
    if formato == "pct":
        return f"{valor:.1%}"
    if formato == "dias":
        return f"{valor:,.0f} días"
    return f"{valor:,.2f} veces"


def resumen_metrica(serie, periodos):
    """Último valor, mediana, rango y percentil de una serie; `periodos` mapea fecha a '2026-Q3'."""
    s = serie.dropna()
    if s.empty:
        return None
    ultimo = s.iloc[-1]
    return {
        "ultimo": ultimo, "periodo_ultimo": periodos[s.index[-1]],
        "mediana": s.median(),
        "minimo": s.min(), "periodo_minimo": periodos[s.idxmin()],
        "maximo": s.max(), "periodo_maximo": periodos[s.idxmax()],
        "percentil": float((s <= ultimo).mean()), "n": len(s),
    }


def posicion_texto(percentil):
    """Dónde está el último valor respecto a su historia, en palabras."""
    if percentil <= 0.25:
        return "en el cuarto más bajo de su historia en este periodo"
    if percentil <= 0.5:
        return "por debajo de lo habitual"
    if percentil <= 0.75:
        return "por encima de lo habitual"
    return "en el cuarto más alto de su historia en este periodo"


def panel_lectura(st, clave, resumen, experto):
    """Dibuja el recuadro 'Cómo leer esta métrica' tras elegir una métrica."""
    _, _, formato, formula = CATALOGO[clave]
    alto, ojo = LECTURA[clave]
    st.markdown(f"**Cómo leer esta métrica.** Un valor alto significa: {alto[0].lower() + alto[1:]} {ojo}")
    if resumen is None:
        return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Último ({resumen['periodo_ultimo']})", formatear(resumen["ultimo"], formato))
    c2.metric("Valor típico (mediana)", formatear(resumen["mediana"], formato))
    c3.metric(f"Mínimo ({resumen['periodo_minimo']})", formatear(resumen["minimo"], formato))
    c4.metric(f"Máximo ({resumen['periodo_maximo']})", formatear(resumen["maximo"], formato))
    st.info(
        f"**Qué significa.** La mediana ({formatear(resumen['mediana'], formato)}) es el valor del medio: la mitad de "
        "los trimestres estuvo por debajo y la otra mitad por encima. El último valor "
        f"({formatear(resumen['ultimo'], formato)}) está {posicion_texto(resumen['percentil'])}: es mayor o igual que "
        f"{resumen['percentil']:.0%} de los {resumen['n']} trimestres con dato en el periodo elegido."
        + (f" Fórmula: {formula}" if experto else ""))
