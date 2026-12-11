# Diseño de datos y flujo de actualización

## Decisiones (confirmadas)
| Tema | Decisión |
|---|---|
| Fuente | SEC EDGAR: formularios 10-Q y 10-K (APIs de data.sec.gov, formato JSON) |
| Método | Con código (`requests`): un script construye y valida el CSV |
| Cobertura | Desde la salida a bolsa (29 de junio de 2010; primeros reportes de 2010) hasta el último trimestre reportado |
| Segmentos | Se extraen desde el inicio (columnas opcionales); el análisis por segmento queda para la v3 |
| Unidades | Millones de USD (acciones en millones) |
| La app | Solo lee el CSV; no consulta la SEC mientras corre |

## Archivo
`data/estados_financieros_trimestrales.csv`: una fila por trimestre.

## Columnas
| Grupo | Columnas |
|---|---|
| Identificación | `periodo`, `fecha_fin`, `origen` (10-Q, 10-K o derivado) |
| Resultados | `ingresos_totales`, `costo_ventas`, `gastos_id`, `gastos_venta_admin`, `utilidad_operativa`, `gastos_intereses`, `utilidad_neta`, `depreciacion_amortizacion` |
| Balance | `efectivo_e_inversiones`, `cuentas_por_cobrar`, `inventarios`, `activo_circulante`, `activo_total`, `pasivo_circulante`, `deuda_total`, `pasivo_total`, `capital_contable` |
| Flujo | `flujo_operativo`, `capex`, `compensacion_acciones` |
| Segmentos (opcionales) | `ingresos_automotriz`, `ingresos_energia`, `ingresos_servicios_otros` |

## Periodo de análisis
El CSV guarda todo el histórico. La app permite elegir el rango de periodos (casilla o control deslizante), para no mezclar etapas muy distintas de la empresa sin querer. Por defecto se muestra todo el historial, y la app avisa cuando una métrica tenga huecos en el rango elegido.

## Reglas de construcción
1. No hay 10-Q del cuarto trimestre: resultados y flujo del Q4 = año completo − (Q1+Q2+Q3). Marcar `origen = derivado`.
2. En los 10-Q el flujo de efectivo viene acumulado en el año: hay que des-acumularlo.
3. El balance del Q4 es el de cierre de año.
4. Reexpresiones: usar la versión más reciente de cada cifra y anotarlo.
5. Los primeros años pueden tener partidas faltantes o etiquetadas distinto: documentar cada hueco en lugar de rellenarlo.
6. Las métricas por acción (P/U) se dejan para la v2 por los splits.

## Validaciones (antes de analizar)
- Activo total = Pasivo total + Capital contable.
- Ingresos − Costo de ventas = Utilidad bruta reportada.
- Suma de los cuatro trimestres = año completo.
- Suma de segmentos = ingresos totales.
- Sin vacíos ni duplicados en `periodo`.

## Acceso a la SEC
- Declarar un `User-Agent` con identificación y contacto.
- Máximo 10 solicitudes por segundo.
- El contacto va en una variable de entorno o `.env` (excluido en `.gitignore`), nunca en el código.

## Actualización
| Etapa | Mecanismo |
|---|---|
| v1 | `actualizar_datos.py` se ejecuta a mano cuando sale un reporte; commit del CSV |
| v2 | GitHub Action programada que ejecuta el script y hace commit; Render redespliega |

## Fuera de alcance
Proyecciones y estimaciones de analistas.
