# Diseño de la aplicación

## Objetivo
Acercar a estudiantes de análisis de la información financiera y a público general a lo que se puede aprender al analizar una empresa, usando a Tesla como caso: cómo cambió su estrategia, cómo se financió su crecimiento y cómo aprovechó la escala.

## Estructura
Cada capítulo responde una pregunta y vive en `capitulos/<nombre>.py` con una función `mostrar(m, o)`. `m` son las métricas calculadas (`metricas.calcular`) y `o` son las opciones elegidas (periodo, 12 meses, modo experto).

| Capítulo | Pregunta |
|---|---|
| Inicio | ¿Qué es lo más importante hoy? |
| Resumen ejecutivo | ¿Qué se concluye de todo el análisis? |
| 1. La historia | ¿Cómo se transformó Tesla? |
| 2. Cómo cambió el modelo de negocio | ¿Qué parte del negocio cambió en cada etapa? |
| 3. Entorno externo y estructura del sector | ¿Qué fuerzas externas y del sector presionan o favorecen a Tesla? |
| 4. Negocio hoy, competencia y riesgos | ¿Cómo gana dinero, contra quién compite y qué puede salir mal? |
| 5. Cómo se financió el crecimiento | ¿De dónde salió el dinero para crecer? |
| 6. Economías de escala | ¿Al vender más, cada dólar vendido cuesta menos? |
| 7. Los análisis financieros | ¿Qué dice cada análisis clásico y qué no puede decir? |
| 8. Tesla frente a sus pares | ¿Lo que se ve en Tesla es normal en el sector? |
| 9. Matriz de riesgos | ¿Qué riesgos pesan más y qué dato vigilar? |
| 10. Valuación y escenarios | ¿Qué paga el mercado y qué tendría que pasar para justificarlo? |
| 11. Mercado por rama | ¿Qué tan grande es cada mercado y qué parte tiene Tesla? |
| Laboratorio | ¿Cómo se comporta cualquier métrica? |

## Dos niveles de lectura
- **General:** títulos en lenguaje sencillo ("Ganancia por cada dólar vendido, antes de gastos") y un panel "Cómo leer esta métrica" tras cada selección.
- **Experto:** nombres técnicos, fórmulas y puente DuPont.

## Etapas
Cinco etapas propuestas (`metricas.ETAPAS`): Probar la idea (2010-2012), Del lujo al volumen (2013-2016), Producción masiva (2017-2019), Escala global (2020-2023) y Presión y apuestas nuevas (2024-2026). Son una convención de lectura, no cortes oficiales.

## Paleta de colores
Cada color tiene una sola función en toda la app (`capitulos/comun.py`):
- Azul: lo que entra (ventas, efectivo que genera la operación).
- Naranja: lo que sale (capex).
- Blanco o casi negro según el tema: resultado neto, mediana y hechos clave.
- Dorado: el trimestre más reciente.
- Grises alternados: franjas de etapas.
- Escala de temperatura (azul a rojo, sin centro pálido): evolución en el tiempo en las dispersiones.

La app detecta el tema claro u oscuro y ajusta fondo y textos de las gráficas.

## Criterios de interpretación
- Los hallazgos automáticos (H1 a H4) y sus umbrales están en `docs/diccionario_metricas.md`.
- Las lecturas automáticas se redactan con cautela: una correlación o una coincidencia es una pista, no una causa.
- Todo es descriptivo: sin recomendaciones de compra o venta.

## Canvas por etapa
El capítulo 2 rellena los nueve bloques del Business Model Canvas en cada etapa (`data/canvas.json`). Cada celda tiene un resumen, un texto, su fuente y una clasificación frente a la etapa anterior: *Nuevo* (aparece algo que antes no existía), *Cambia* (el bloque se transforma) o *Se mantiene*; la primera etapa es el punto de partida. La clasificación es un criterio del análisis. Las celdas de costos llevan cifras entre llaves que `modelo_negocio.py` calcula con los estados financieros de la etapa, y `tests/test_modelo_negocio.py` comprueba que estén los nueve bloques en cada etapa, que todo tenga fuente https y que ningún texto muestre valores vacíos.

## Datos cualitativos
El capítulo 3 no sale de los estados financieros sino de `data/negocio.json`: ramas, rivales, FODA y segmentos anuales. Cada dato lleva su enlace, el texto del enlace es el sitio que lo publicó y `tests/test_negocio.py` comprueba que todos tengan fuente y que los segmentos sumen los ingresos del CSV. La «madurez» de cada rama es una clasificación propia, y se dice así en la app.

El FODA se amplía con una matriz de estrategias (`estrategias` en el mismo JSON): FO (Max-Max), DO (Min-Max), FA (Max-Min) y DA (Min-Min). Cada una indica los puntos del FODA que cruza (F1, D2, O3, A4...), su estado (En marcha, Anunciado o Propuesta del análisis) y qué indicador vigilar; las que no son propuestas llevan evidencia con fuente. Las pruebas verifican que cada tipo cruce los cuadrantes que le corresponden.

## Pendiente
Comparativo financiero con pares (empresas que reportan a la SEC), escenarios y valuación con precio, despliegue en Render y actualización automática de los datos.

## Entorno y sector
El capítulo 3 recoge 14 hechos del entorno en los seis factores del PESTEL y las cinco fuerzas de Porter (`data/entorno.json`). Cada hecho lleva efecto (amenaza, oportunidad o mixto), impacto, texto y fuentes https; cada fuerza lleva intensidad y evidencias. La clasificación es un criterio del análisis. `tests/test_entorno_sector.py` comprueba la estructura, los valores válidos y que toda afirmación tenga fuente.

## Comparativo con pares
El capítulo 8 compara cinco razones sobre ventas de Tesla con GM, Ford, Rivian y Lucid. `actualizar_pares.py` baja sus 10-K de la SEC (usa `SEC_USER_AGENT` del `.env`, igual que `actualizar_datos.py`) y escribe `data/pares_anuales.csv`. Si el archivo no existe, el capítulo avisa cómo generarlo. Cada partida usa la primera etiqueta contable disponible; si una empresa usa otra, la razón queda vacía y el script lo muestra en su reporte de cobertura. GM y Ford incluyen brazos financieros, lo que limita la comparabilidad.

## Matriz de riesgos
El capítulo 9 toma ocho hechos adversos del capítulo 3 (`ref` en `data/riesgos.json`), hereda su impacto y sus fuentes, y les asigna una probabilidad (baja, media, alta o ya presente) y un indicador a vigilar. La probabilidad es un criterio del análisis. Puntaje = impacto (1 a 3) × probabilidad (1 a 4). `tests/test_riesgos.py` comprueba que cada referencia exista y que los valores sean válidos.

En la primera descarga, la cobertura mostró tres huecos que se corrigieron: Tesla no tenía ingresos (la columna se llamaba distinto), Ford cambió de etiqueta de ingresos en 2025 y de utilidad neta en 2019, 2020 y 2025. `actualizar_pares.py` ahora combina varias etiquetas año por año. General Motors no publica su gasto en I+D con una etiqueta de la SEC, por lo que queda vacío. `data/pares_anuales.csv` se versiona para que la app funcione sin descargar nada.

## Valuación y escenarios
El capítulo 10 usa la cotización diaria (datos públicos de mercado, sin clave, descargados con `actualizar_precio.py` desde Stooq o, si falla, Yahoo Finance) y las acciones en circulación que Tesla declara a la SEC. Con las cifras de los últimos 12 meses calcula capitalización, valor de empresa y múltiplos. La parte central es una cuenta inversa: dado un margen neto y un múltiplo precio/utilidad dentro de N años y una tasa de descuento, cuánto tienen que crecer las ventas cada año para que el precio de hoy se justifique (fórmula exacta en `valuacion.py`). Los tres escenarios son supuestos ilustrativos y editables, no pronósticos. No incluye datos de ninguna cuenta de corretaje. Si los archivos de precio no existen, el capítulo avisa cómo generarlos.

## Mercado por rama
El capítulo 11 (`data/mercado.json`) da, para cada rama del capítulo 4, dos o más indicadores de tamaño del mercado con año y fuente, y una lectura. Donde existe un dato, añade la parte de Tesla: puede ser un dato directo (energía, carga) o un cálculo propio con dos cifras de fuentes distintas (coches: entregas de Tesla ÷ ventas mundiales de eléctricos de batería; robótica: robots enviados por Tesla ÷ total mundial). Las barras no son comparables entre sí porque cada una usa su base, año y alcance. Las cifras vienen de firmas de investigación y prensa especializada; donde las firmas no coinciden (robots humanoides, chips) se muestran las dos cifras. Para conducción autónoma no hay una cifra pública de viajes de Tesla comparable con la de Waymo, y se dice así. `tests/test_mercado.py` comprueba que estén las seis ramas, que toda cifra tenga fuente https y que las cuotas estén entre 0 y 100.

## Actualización automática de la cotización
El flujo `.github/workflows/actualizar_precio.yml` corre de lunes a viernes a las 22:30 UTC (después del cierre de Nueva York, con o sin horario de verano) y también a mano desde la pestaña Actions. Instala pandas y requests, ejecuta `actualizar_precio.py` y, si `data/precio_tsla.csv` cambió, lo sube con un commit del bot de GitHub. Solo toca datos públicos de mercado; no usa claves ni secretos. Las acciones en circulación (`data/acciones_tsla.json`) cambian cada trimestre y se actualizan en local con `actualizar_datos.py` y `actualizar_precio.py`, porque los datos crudos de la SEC no se versionan. Si el servicio de Render tiene el despliegue automático activo, cada commit del bot lo vuelve a desplegar con la cotización nueva.

## Resumen ejecutivo
Es el primer capítulo después de la portada y se escribió al final. No lleva número para no renumerar los demás. Cada cifra sale de `resumen.py`, que reutiliza `metricas`, `pares`, `riesgos`, `valuacion` y `mercado`; ningún número está escrito a mano, así que el texto se mantiene correcto cuando cambian los datos (los bloques de pares y valuación avisan si falta su CSV). Las conclusiones se redactan con reglas sobre las cifras (por ejemplo, si el margen está por debajo de su máximo o si el crecimiento exigido supera el observado), así que no afirman nada que los datos no sostengan; al pie se muestra la fecha de corte de cada fuente. Los textos escritos a mano de los capítulos 3, 9 y 11 (entorno, riesgos y mercado) son de la fecha de redacción y llevan año y fuente; hay que revisarlos de forma periódica. Estructura: tres cifras clave, siete bloques (qué pasó, cómo se pagó el crecimiento, economías de escala, pares, riesgos, qué exige la cotización y dónde juega Tesla), conclusiones y un desplegable con límites y siguientes pasos. Es descriptivo: la valuación se presenta como los supuestos que exige la cotización, no como un pronóstico. `tests/test_resumen.py` comprueba la coherencia de las cifras con sus módulos de origen.
