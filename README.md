# Análisis de la información financiera de Tesla (TSLA)

## Qué es
Aplicación web que analiza automáticamente los estados financieros trimestrales de Tesla y facilita su lectura para público general y especializado. El análisis es descriptivo: no ofrece recomendaciones de compra o venta.

## Enlace a la aplicación
_Pendiente: URL de Render._

## Qué incluye
- Resumen de hallazgos automáticos (reglas con umbrales definidos en el diccionario de métricas).
- Cifras clave de los últimos 12 meses.
- Métricas organizadas en bloques: crecimiento, rentabilidad, eficiencia, caja y reinversión.
- Gráficos interactivos: histograma, evolución en el tiempo y dispersión, con selector de periodo y casillas para suavizar con 12 meses y activar el modo experto (nombres técnicos, fórmulas y puente DuPont).

## Estructura del repositorio
- `app.py`: aplicación web (Streamlit).
- `metricas.py`: cálculo de métricas y hallazgos, compartido por la app y las pruebas.
- `actualizar_datos.py`: descarga los datos de la SEC y reconstruye el CSV (`python actualizar_datos.py`).
- `data/estados_financieros_trimestrales.csv`: 67 trimestres, en millones de USD.
- `notebooks/EDA.ipynb`: análisis exploratorio.
- `docs/`: diseño de los datos y diccionario de métricas.
- `tests/`: pruebas (`pytest`).
- `requirements.txt`: dependencias de la app.

## Cómo ejecutarla
```
pip install -r requirements.txt
streamlit run app.py
```

## Datos
Fuente: reportes 10-Q y 10-K de Tesla ante la SEC (EDGAR, API companyfacts). Periodo: 2010-T1 a 2026-T3. El cuarto trimestre se calcula como el año completo menos los tres primeros trimestres.

## Limitaciones
- Tesla combina varios negocios, así que la comparación con otras empresas no es directa. La primera versión compara a Tesla con su propia historia.
- Datos de 2010 y principios de 2011 parciales; la deuda total tiene huecos en varios trimestres.
- Las cifras por segmento no están disponibles en esta versión.
