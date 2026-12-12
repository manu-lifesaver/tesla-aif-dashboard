# Tesla en cifras: su historia a través de los estados financieros

Aplicación web (Streamlit) que cuenta cómo ha cambiado Tesla desde 2010 a partir de sus estados financieros públicos, y que sirve de primer acercamiento al análisis de la información financiera. Es un análisis descriptivo y educativo: no es una recomendación de compra o venta.

## Enlace a la aplicación
_Pendiente: URL de Render._

## Qué incluye
- **Inicio:** hallazgos automáticos y cifras clave de los últimos 12 meses.
- **1. La historia:** ventas en escala logarítmica, cinco etapas y 11 hechos estratégicos, cada uno con su fuente.
- **2. Negocio, competencia y riesgos:** cómo gana dinero Tesla por segmento, sus seis ramas (coches, energía, conducción autónoma, carga, robótica y chips) con 2 o 3 rivales por rama, y un FODA con la evidencia y la fuente de cada punto.
- **3. Cómo se financió el crecimiento:** efectivo que genera la operación frente a la inversión (capex), por periodo, acumulado y por etapa.
- **4. Economías de escala:** cómo cambian márgenes y gastos por dólar vendido cuando crecen las ventas, y qué medidas son evidencia directa y cuáles no.
- **5. Los análisis financieros:** análisis vertical, horizontal, liquidez y deuda, DuPont y capital de trabajo, cada uno con para qué sirve y qué no puede decir.
- **Laboratorio:** histograma, evolución y dispersión de cualquier métrica, con una explicación de cómo leerla.
- **Modo experto:** nombres técnicos, fórmulas y puente DuPont. Funciona en tema claro y oscuro.

## Estructura del repositorio
- `app.py`: punto de entrada de la aplicación (menú de capítulos y opciones).
- `capitulos/`: una página por capítulo (`inicio`, `negocio`, `historia`, `financiamiento`, `escala`, `analisis`, `laboratorio`) y utilidades comunes de estilo (`comun.py`).
- `narrativa.py`: texto narrativo de cada etapa de la historia, calculado con las cifras reales.
- `negocio.py`: carga y valida los datos cualitativos del capítulo 2 (`data/negocio.json`).
- `metricas.py`: cálculo de métricas, hallazgos, etapas y financiamiento; lo usan la app y las pruebas.
- `catalogo.py`: nombres, fórmulas y explicación de cada métrica.
- `actualizar_datos.py`: descarga los datos de la SEC y reconstruye el CSV (`python actualizar_datos.py`).
- `data/estados_financieros_trimestrales.csv`: 67 trimestres, 2010-T1 a 2026-T3, en millones de USD.
- `data/linea_de_tiempo.csv`: hechos estratégicos con su fuente.
- `data/negocio.json`: ramas, rivales, FODA y segmentos anuales; cada dato lleva su enlace.
- `notebooks/EDA.ipynb`: análisis exploratorio.
- `docs/`: diseño de los datos, diccionario de métricas y diseño de la app.
- `tests/`: pruebas (`pytest`).
- `requirements.txt`: dependencias de la app.

## Cómo ejecutarla
```
pip install -r requirements.txt
streamlit run app.py
```
Para las pruebas: `pip install pytest` y luego `pytest`.

## Datos
Fuente: reportes 10-Q y 10-K de Tesla ante la SEC (EDGAR, API companyfacts). El cuarto trimestre se calcula como el año completo menos los tres primeros trimestres. Los hechos de la línea de tiempo y los datos del capítulo 2 citan fuentes públicas en `data/linea_de_tiempo.csv` y `data/negocio.json`. Las cifras de rivales (BYD, Waymo, Unitree y otros) vienen de prensa especializada, no de la SEC.

## Limitaciones
- Los análisis financieros comparan a Tesla con su propia historia. Los rivales aparecen solo con datos operativos (ventas, GWh, viajes), no con estados financieros.
- Los datos de 2010 y principios de 2011 son parciales; la deuda total tiene huecos en varios trimestres.
- Las cifras por segmento (automotriz y energía) son anuales, de 2023 a 2025, y solo se usan en el capítulo 2. Robotaxi, Optimus y chips no tienen cifras propias.
- Las cinco etapas son una propuesta para ordenar la lectura de los datos, no cortes oficiales de la empresa.
- Los hechos de la línea de tiempo provienen en parte de prensa y resúmenes históricos.
