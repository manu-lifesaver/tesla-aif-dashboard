# Análisis de la información financiera de Tesla (TSLA)

> Borrador. Se completa al terminar la v1.

## Qué es
Aplicación web que analiza automáticamente los estados financieros de Tesla y facilita su lectura para público general y especializado. El análisis es descriptivo: no ofrece recomendaciones de compra o venta.

## Enlace a la aplicación
_Pendiente: URL de Render._

## Qué incluye
- Resumen de hallazgos automáticos.
- Métricas organizadas en bloques (crecimiento, rentabilidad, eficiencia, caja y reinversión).
- Gráficos interactivos: histograma, dispersión y casillas para elegir qué ver.

## Estructura del repositorio
- `app.py`: aplicación web (Streamlit).
- `requirements.txt`: dependencias.
- `data/`: datos usados.
- `notebooks/EDA.ipynb`: análisis exploratorio.
- `docs/diccionario_metricas.md`: definición de cada métrica.

## Datos
_Pendiente: fuente (reportes públicos ante la SEC), periodo y fecha de descarga._

## Limitaciones
Tesla combina varios negocios, así que la comparación con otras empresas no es directa. La primera versión compara a Tesla con su propia historia.
