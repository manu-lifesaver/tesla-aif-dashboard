# Diccionario de métricas MECE: análisis de la información financiera de Tesla (TSLA)

> Documento base de la app. Cada métrica vive en **un solo bloque**; si otro bloque la necesita, la **referencia** pero no la recalcula. El análisis es **descriptivo**: no contiene recomendaciones de compra o venta.

## 1. Cómo se organiza

**Ejes**

| Eje | Opciones |
|---|---|
| **Bloque** (qué se mide) | 1 Crecimiento · 2 Rentabilidad · 3 Eficiencia · 4 Liquidez y solvencia · 5 Caja y reinversión · 6 Mercado |
| **Periodo** (corte transversal) | Trimestre · TTM (últimos 12 meses) · Año |
| **Segmento** (corte transversal) | Total · cada segmento que reporte la empresa |

**Reglas para mantenerlo MECE**
1. Una métrica pertenece a **un único bloque** (el de la pregunta que responde).
2. Los **bloques no comparten fórmulas**: si DuPont usa el margen neto, lo toma del bloque 2.
3. **Periodo y segmento no son bloques**: se aplican sobre cualquier métrica.
4. Si una métrica no se puede calcular por falta de dato, la app lo indica en vez de estimarlo.

**Convenciones de cálculo**
- **Saldos de balance:** usar el **promedio** entre el inicio y el fin del periodo cuando la razón mezcla balance con resultados (rotaciones, ROA, ROE). Indicar si se usa el saldo final.
- **TTM:** suma de los **últimos cuatro trimestres** en partidas de resultados y flujo.
- **Interanual (YoY):** compara contra el **mismo periodo del año anterior** (evita la estacionalidad).
- Las cifras salen de los **reportes públicos ante la SEC** (formularios 10-Q y 10-K).

---

## 2. Bloque 1: Crecimiento
**Pregunta:** ¿cuánto crece y de dónde viene?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Crecimiento de ingresos YoY | (Ingresos t / Ingresos mismo periodo año anterior) − 1 | Estado de resultados | Ritmo de expansión sin efecto estacional |
| Crecimiento de ingresos QoQ | (Ingresos t / Ingresos t−1) − 1 | Estado de resultados | Cambio de tendencia reciente |
| CAGR de ingresos | (Ingresos final / Ingresos inicial)^(1/años) − 1 | Estado de resultados | Crecimiento anual compuesto de largo plazo |
| Crecimiento de utilidad operativa YoY | (Utilidad operativa t / mismo periodo año anterior) − 1 | Estado de resultados | Si el crecimiento llega a la utilidad |
| Mezcla de ingresos por segmento | Ingresos del segmento / Ingresos totales | Notas por segmento | De qué negocio depende el crecimiento |

---

## 3. Bloque 2: Rentabilidad
**Pregunta:** ¿cuánto gana por cada peso vendido?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Margen bruto | (Ingresos − Costo de ventas) / Ingresos | Estado de resultados | Rentabilidad de producir y vender |
| Margen operativo | Utilidad operativa / Ingresos | Estado de resultados | Rentabilidad tras gastos operativos |
| Margen EBITDA | (Utilidad operativa + Depreciación y amortización) / Ingresos | Resultados y flujo | Rentabilidad operativa antes de no-caja |
| Margen neto | Utilidad neta / Ingresos | Estado de resultados | Lo que queda al accionista por peso vendido |
| Gastos de venta y administración (% de ingresos) | Gastos de venta y administración / Ingresos | Estado de resultados | Peso de la estructura comercial y administrativa |

---

## 4. Bloque 3: Eficiencia
**Pregunta:** ¿qué tan bien usa los recursos que tiene?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Rotación de activos | Ingresos / Activo total promedio | Resultados y balance | Ingresos generados por peso de activos |
| Rotación de inventarios | Costo de ventas / Inventario promedio | Resultados y balance | Veces que se renueva el inventario |
| Días de inventario | 365 / Rotación de inventarios | Derivada | Cuánto tarda en venderse |
| Rotación de cuentas por cobrar | Ingresos / Cuentas por cobrar promedio | Resultados y balance | Eficiencia de cobranza |
| Días de cobro | 365 / Rotación de cuentas por cobrar | Derivada | Plazo promedio de cobro |
| ROA | Utilidad neta / Activo total promedio | Resultados y balance | Rendimiento sobre todos los activos |
| Multiplicador de capital | Activo total promedio / Capital contable promedio | Balance | Apalancamiento usado en DuPont |
| ROE | Utilidad neta / Capital contable promedio | Resultados y balance | Rendimiento para el accionista |
| **Puente DuPont** | ROE = Margen neto (bloque 2) × Rotación de activos × Multiplicador de capital | Derivada | Explica **por qué** cambió el ROE |

---

## 5. Bloque 4: Liquidez y solvencia
**Pregunta:** ¿puede pagar lo que debe y qué tan apalancada está?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Razón circulante | Activo circulante / Pasivo circulante | Balance | Capacidad de pago de corto plazo |
| Prueba ácida | (Activo circulante − Inventarios) / Pasivo circulante | Balance | Liquidez sin depender de vender inventario |
| Razón de efectivo | (Efectivo + Inversiones de corto plazo) / Pasivo circulante | Balance | Liquidez inmediata |
| Deuda total / Capital contable | Deuda total / Capital contable | Balance | Nivel de apalancamiento |
| Pasivo total / Activo total | Pasivo total / Activo total | Balance | Proporción de activos financiada con deuda y pasivos |
| Deuda neta | Deuda total − Efectivo e inversiones | Balance | Endeudamiento descontando la caja (puede ser negativa) |
| Cobertura de intereses | Utilidad operativa / Gastos por intereses | Estado de resultados | Cuántas veces cubre los intereses |

---

## 6. Bloque 5: Caja y reinversión
**Pregunta:** ¿cuánto efectivo genera y en qué lo reinvierte?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Flujo de efectivo operativo (FEO) | Dato reportado | Estado de flujo de efectivo | Caja que genera el negocio |
| Capex | Compras de activo fijo | Estado de flujo de efectivo | Inversión en capacidad |
| **Flujo libre de efectivo (FCF)** | FEO − Capex | Derivada | Caja disponible tras invertir |
| Margen de FCF | FCF / Ingresos | Derivada | Caja libre por peso vendido |
| **Conversión de caja** | FEO / Utilidad neta | Derivada | **Calidad de la utilidad:** si se convierte en efectivo |
| Capex / Ingresos | Capex / Ingresos | Derivada | Intensidad de capital |
| I+D / Ingresos | Gasto de I+D / Ingresos | Estado de resultados | Esfuerzo de innovación |
| Compensación en acciones / Ingresos | Compensación basada en acciones / Ingresos | Flujo de efectivo | Costo no monetario que diluye al accionista |

---

## 7. Bloque 6: Mercado
**Pregunta:** ¿qué ha hecho el precio y qué descuenta el mercado?

| Métrica | Fórmula | Datos de origen | Cómo leerla |
|---|---|---|---|
| Retorno diario | Cierre t / Cierre t−1 − 1 | Precios históricos | Variación del día |
| Retorno acumulado | Cierre final / Cierre inicial − 1 | Precios históricos | Resultado total del periodo |
| Volatilidad anualizada | Desv. estándar de retornos diarios × √252 | Precios históricos | Magnitud de las oscilaciones |
| Máxima caída (*max drawdown*) | Mayor caída desde un máximo previo hasta un mínimo posterior | Precios históricos | Peor pérdida pico-valle |
| Beta frente a un índice | Covarianza(retorno, índice) / Varianza(índice) | Precios del activo y del índice | Sensibilidad al mercado |
| Precio / Utilidad (P/U) | Precio / Utilidad por acción (TTM) | Precio y resultados | Cuánto paga el mercado por peso de utilidad |
| Precio / Ventas (P/V) | Capitalización / Ingresos (TTM) | Precio, acciones e ingresos | Útil cuando la utilidad es baja o inestable |

---

## 8. Hallazgos automáticos (reglas de ejemplo)
La app genera frases descriptivas cuando se cumple una regla. Cada regla usa métricas de **un solo bloque** o del cruce explícito indicado.

| # | Regla | Ejemplo de texto |
|---|---|---|
| H1 | Ingresos suben y margen operativo baja (bloques 1 y 2) | "Los ingresos crecieron X % interanual, pero el margen operativo bajó Y puntos" |
| H2 | Conversión de caja < 1 (bloque 5) | "Por cada peso de utilidad neta, el flujo operativo fue de Z" |
| H3 | Cambio del ROE explicado por DuPont (bloque 3) | "El ROE cambió principalmente por el margen / la rotación / el apalancamiento" |
| H4 | Capex / Ingresos sube (bloque 5) | "La inversión en capacidad pasó de A % a B % de los ingresos" |
| H5 | Deuda neta negativa (bloque 4) | "La caja supera a la deuda en N millones" |
| H6 | Volatilidad alta frente al histórico (bloque 6) | "La volatilidad actual es X veces la mediana histórica" |

### Umbrales definidos para la v1
Las reglas comparan los **últimos 12 meses (TTM)** contra los de **hace cuatro trimestres**, para evitar la estacionalidad. Los umbrales son puntos de partida y se calibran con la tabla de disparos del EDA (`notebooks/EDA.ipynb`, sección 4).

| # | Se dispara cuando | Umbral |
|---|---|---|
| H1 | Los ingresos TTM crecen y el margen operativo TTM baja | Ingresos > 0 % y caída del margen ≥ 0.5 puntos porcentuales |
| H2 | La utilidad no se convierte en caja | Conversión de caja < 1, solo con utilidad neta positiva |
| H3 | El ROE cambia de forma apreciable | Cambio ≥ 1 punto porcentual. Se atribuye al factor DuPont (margen, rotación o apalancamiento) con mayor cambio relativo (diferencia de logaritmos) |
| H4 | Sube la intensidad de capital | Capex / ingresos sube ≥ 1 punto porcentual |
| H5, H6 | Pertenecen a la v2 (bloques 4 y 6) | Umbrales por definir antes de programarlas |

Si una regla necesita una métrica que no se puede calcular (por ejemplo, una utilidad neta negativa para la conversión de caja), **no se dispara** y la app lo indica.

---

## 9. Modos de lectura
| Modo | Qué muestra |
|---|---|
| **General** (por defecto) | Resumen de una pantalla con los 3 o 4 hallazgos principales y gráficos simples |
| **Experto** (casilla) | Fórmulas, tablas completas, corte por segmento y puente DuPont |

---

## 10. Comparabilidad (limitaciones declaradas)
- Tesla combina varios negocios: una comparación con un único grupo de competidores **no es directa**.
- Primera versión: Tesla frente a **su propia historia**.
- Mejora futura: comparar **por segmento** con pares de cada industria y, opcionalmente, una **referencia compuesta** ponderada por la mezcla de ingresos.
- Las diferencias de **normas contables** entre empresas de distintos países pueden afectar algunas razones.

## 11. Alcance por versión

| Versión | Contenido |
|---|---|
| **v1 (proyecto del sprint)** | Bloques 1, 2, 3 y 5, corte por periodo, 3 o 4 hallazgos, histograma, dispersión y casillas |
| **v2** | Bloques 4 y 6, puente DuPont completo, modo experto |
| **v3** | Corte por segmento y comparación con pares por segmento |
