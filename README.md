# Tesla en cifras: su historia a través de los estados financieros

Aplicación web (Streamlit) que cuenta cómo ha cambiado Tesla desde 2010 a partir de sus estados financieros públicos, y que sirve de primer acercamiento al análisis de la información financiera. Es un análisis descriptivo y educativo: no es una recomendación de compra o venta.

## Enlace a la aplicación
**App en línea:** https://tesla-aif-dashboard.onrender.com/

_Está en el plan gratuito de Render: si lleva un rato sin visitas, la primera carga puede tardar cerca de un minuto._

## Qué incluye
- **Inicio:** hallazgos automáticos y cifras clave de los últimos 12 meses.
- **Resumen ejecutivo:** una página con lo esencial de los once capítulos (historia, financiamiento, escala, pares, riesgos, valuación y mercado), con cifras calculadas por la propia app, y las conclusiones.
- **1. La historia:** ventas en escala logarítmica, cinco etapas y 11 hechos estratégicos, cada uno con su fuente.
- **2. Cómo cambió el modelo de negocio:** el Business Model Canvas de Tesla (nueve bloques) rellenado en cada una de las cinco etapas, con lo que es nuevo, lo que cambia y lo que se mantiene, una matriz de cambios entre etapas y las fuentes de cada celda; junto a cada canvas, las cifras financieras de la etapa.
- **3. Entorno externo y estructura del sector:** el entorno de Tesla en seis factores (PESTEL: político, económico, social, tecnológico, ecológico y legal), cada hecho clasificado como amenaza, oportunidad o efecto mixto con su impacto, y las cinco fuerzas de Porter con su intensidad y la evidencia de cada una.
- **4. Negocio hoy, competencia y riesgos:** cómo gana dinero Tesla por segmento, sus seis ramas (coches, energía, conducción autónoma, carga, robótica y chips) con 2 o 3 rivales por rama, un FODA con la evidencia y la fuente de cada punto, y un FODA ampliado con estrategias cruzadas (Max-Max, Min-Max, Max-Min y Min-Min), cada una con su estado y qué vigilar.
- **5. Cómo se financió el crecimiento:** efectivo que genera la operación frente a la inversión (capex), por periodo, acumulado y por etapa.
- **6. Economías de escala:** cómo cambian márgenes y gastos por dólar vendido cuando crecen las ventas, y qué medidas son evidencia directa y cuáles no.
- **7. Los análisis financieros:** análisis vertical, horizontal, liquidez y deuda, DuPont y capital de trabajo, cada uno con para qué sirve y qué no puede decir.
- **8. Tesla frente a sus pares:** cinco razones sobre ventas (márgenes operativo y neto, I+D, capex y flujo operativo) de Tesla frente a General Motors, Ford, Rivian y Lucid, con la posición de Tesla en el último año y advertencias de comparabilidad.
- **9. Matriz de riesgos e indicadores a vigilar:** ocho riesgos del entorno ordenados por probabilidad e impacto (los que ya ocurrieron y los posibles), con el dato concreto que conviene seguir para saber si empeoran.
- **10. Valuación y escenarios:** qué paga el mercado hoy (capitalización y múltiplos), cuánto tendrían que crecer las ventas para justificar el precio según el margen y el múltiplo que se suponga, y tres escenarios con supuestos editables. Descriptivo, no es una recomendación.
- **11. Mercado por rama:** el tamaño y el ritmo del mercado de cada una de las seis ramas (coches, energía, conducción autónoma, carga, robótica y chips) y la parte que tiene Tesla donde existe un dato medible.
- **Laboratorio:** histograma, evolución y dispersión de cualquier métrica, con una explicación de cómo leerla.
- **Modo experto:** nombres técnicos, fórmulas y puente DuPont. Funciona en tema claro y oscuro.

## Estructura del repositorio
- `app.py`: punto de entrada de la aplicación (menú de capítulos y opciones).
- `capitulos/`: una página por capítulo (`inicio`, `historia`, `modelo`, `negocio`, `financiamiento`, `escala`, `analisis`, `laboratorio`) y utilidades comunes de estilo (`comun.py`).
- `narrativa.py`: texto narrativo de cada etapa de la historia, calculado con las cifras reales.
- `negocio.py`: carga y valida los datos cualitativos del capítulo 3 (`data/negocio.json`).
- `actualizar_pares.py`: descarga de la SEC los 10-K de GM, Ford, Rivian y Lucid y arma `data/pares_anuales.csv` (`python actualizar_pares.py`).
- `.github/workflows/actualizar_precio.yml`: GitHub Actions actualiza la cotización cada día hábil después del cierre de EE. UU. y sube el CSV solo si cambió.
- `actualizar_precio.py`: descarga la cotización pública de Tesla y las acciones en circulación (`python actualizar_precio.py`); escribe `data/precio_tsla.csv` y `data/acciones_tsla.json`.
- `resumen.py`: reúne las cifras del resumen ejecutivo reutilizando los demás módulos.
- `mercado.py`: lee `data/mercado.json` (tamaño de mercado por rama y cuotas de Tesla) y calcula los porcentajes.
- `valuacion.py`: múltiplos, crecimiento requerido y escenarios.
- `riesgos.py`: une `data/riesgos.json` con el impacto y las fuentes del entorno y calcula el puntaje de cada riesgo.
- `pares.py`: calcula las razones sobre ventas y las posiciones del comparativo.
- `entorno_sector.py`: lee `data/entorno.json` (PESTEL y cinco fuerzas) y resume los hechos por factor.
- `modelo_negocio.py`: lee el canvas por etapa (`data/canvas.json`), inserta las cifras calculadas y cuenta los cambios entre etapas.
- `metricas.py`: cálculo de métricas, hallazgos, etapas y financiamiento; lo usan la app y las pruebas.
- `catalogo.py`: nombres, fórmulas y explicación de cada métrica.
- `actualizar_datos.py`: descarga los datos de la SEC y reconstruye el CSV (`python actualizar_datos.py`).
- `data/estados_financieros_trimestrales.csv`: 67 trimestres, 2010-T1 a 2026-T3, en millones de USD.
- `data/linea_de_tiempo.csv`: hechos estratégicos con su fuente.
- `data/entorno.json`: los hechos de PESTEL y las cinco fuerzas, con su clasificación, texto y enlaces.
- `data/canvas.json`: los nueve bloques del canvas en cada etapa, con su texto, cómo cambian y sus enlaces.
- `data/negocio.json`: ramas, rivales, FODA y segmentos anuales; cada dato lleva su enlace.
- `notebooks/EDA.ipynb`: análisis exploratorio.
- `docs/`: diseño de los datos, diccionario de métricas y diseño de la app.
- `docs/registro_actividades.csv` y `.md`: registro de horas por actividad y por área del BABOK (IIBA); las horas se calculan con las marcas de tiempo de los commits, así que son aproximadas. `resumen_horas.py` regenera el resumen.
- `tests/`: pruebas (`pytest`).
- `requirements.txt`: dependencias de la app.

## Cómo ejecutarla
```
pip install -r requirements.txt
streamlit run app.py
```
Para las pruebas: `pip install pytest` y luego `pytest`.

## Datos
Fuente: reportes 10-Q y 10-K de Tesla ante la SEC (EDGAR, API companyfacts). El cuarto trimestre se calcula como el año completo menos los tres primeros trimestres. Los hechos de la línea de tiempo y los datos de los capítulos 2, 3 y 4 citan fuentes públicas en `data/linea_de_tiempo.csv`, `data/canvas.json`, `data/entorno.json` y `data/negocio.json`. Las cifras de rivales (BYD, Waymo, Unitree y otros) vienen de prensa especializada, no de la SEC.

## Limitaciones
- Los análisis financieros comparan a Tesla con su propia historia. Los rivales aparecen solo con datos operativos (ventas, GWh, viajes), no con estados financieros.
- Los datos de 2010 y principios de 2011 son parciales; la deuda total tiene huecos en varios trimestres.
- Las cifras por segmento (automotriz y energía) son anuales, de 2023 a 2025, y solo se usan en el capítulo 3. Robotaxi, Optimus y chips no tienen cifras propias.
- En PESTEL y Porter, la clasificación (efecto, impacto, intensidad) es un criterio del análisis; las cifras provienen de prensa y firmas de investigación enlazadas, no de la SEC.
- En el canvas, la clasificación de cada celda (nuevo, cambia, se mantiene) es un criterio del análisis; lo que se afirma en cada una se respalda con su texto y sus enlaces, varios de prensa especializada.
- Las cinco etapas son una propuesta para ordenar la lectura de los datos, no cortes oficiales de la empresa.
- Los hechos de la línea de tiempo provienen en parte de prensa y resúmenes históricos.
