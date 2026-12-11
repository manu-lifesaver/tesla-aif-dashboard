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
| Resultados | `ingresos_totales`, `costo_ventas`, `gastos_id`, `gastos_venta_admin`, `utilidad_operativa`, `gastos_intereses`, `utilidad_neta`, `depreciacion` |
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

## Calidad de los datos (resultado de la primera construcción)
Cobertura: 67 trimestres, de 2010-Q1 a 2026-Q3 (último reporte: 30 de septiembre de 2026).
Todas las validaciones pasan sin diferencias: cuadre del balance, ingresos − costo = utilidad bruta
y suma de los cuatro trimestres = año completo (ingresos, utilidad neta y flujo operativo).

| Columna | Hueco o límite | Causa |
|---|---|---|
| Todas, 2010 | Datos parciales en 2010 | Los reportes de 2010 no traen XBRL; hay cifras solo como comparativos de reportes posteriores |
| Balance | 2011-Q1 vacío | Reporte sin XBRL |
| `gastos_intereses` | 2011 (4 trimestres) | Sin etiqueta en la SEC ese año |
| `depreciacion` | Desde 2011-Q1 | Primera etiqueta disponible |
| `deuda_total` | Hasta 2011-Q3, 2013-Q2 a 2014-Q3 y 2015-Q1 a 2015-Q3 | Etiquetas por identificar (se resuelve en la v2) |
| Segmentos | Vacíos en todo el histórico | `companyfacts` no incluye cifras con dimensión; se buscará otra fuente de la SEC en la v3 |

## Limitaciones conocidas
- `depreciacion` es la depreciación de propiedades, planta y equipo. No incluye amortización de
  intangibles ni deterioro (la línea total del flujo de efectivo es una etiqueta propia de Tesla que
  no está en `companyfacts`). Por eso el EBITDA calculado con ella es conservador.
- `utilidad_neta` es la atribuible a los accionistas de la matriz.
- Balance: todas las partidas de una misma fecha se toman del mismo reporte, para no mezclar cifras
  originales con reexpresadas.
- De 2013-Q3 a 2015-Q3 la comprobación de componentes del capital no cierra (46 a 78 millones sin
  etiqueta identificada). El total del balance sí cuadra.
- El Q4 de resultados y flujo se deriva (año − 9 meses); su `origen` es `derivado`.
