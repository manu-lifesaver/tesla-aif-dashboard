# Diseño de la aplicación

## Objetivo
Acercar a estudiantes de análisis de la información financiera y a público general a lo que se puede aprender al analizar una empresa, usando a Tesla como caso: cómo cambió su estrategia, cómo se financió su crecimiento y cómo aprovechó la escala.

## Estructura
Cada capítulo responde una pregunta y vive en `capitulos/<nombre>.py` con una función `mostrar(m, o)`. `m` son las métricas calculadas (`metricas.calcular`) y `o` son las opciones elegidas (periodo, 12 meses, modo experto).

| Capítulo | Pregunta |
|---|---|
| Inicio | ¿Qué es lo más importante hoy? |
| 1. La historia | ¿Cómo se transformó Tesla? |
| 2. Negocio, competencia y riesgos | ¿Cómo gana dinero, contra quién compite y qué puede salir mal? |
| 3. Cómo se financió el crecimiento | ¿De dónde salió el dinero para crecer? |
| 4. Economías de escala | ¿Al vender más, cada dólar vendido cuesta menos? |
| 5. Los análisis financieros | ¿Qué dice cada análisis clásico y qué no puede decir? |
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

## Datos cualitativos
El capítulo 2 no sale de los estados financieros sino de `data/negocio.json`: ramas, rivales, FODA y segmentos anuales. Cada dato lleva su enlace, el texto del enlace es el sitio que lo publicó y `tests/test_negocio.py` comprueba que todos tengan fuente y que los segmentos sumen los ingresos del CSV. La «madurez» de cada rama es una clasificación propia, y se dice así en la app.

## Pendiente
Comparativo financiero con pares (empresas que reportan a la SEC), escenarios y valuación con precio, despliegue en Render y actualización automática de los datos.
