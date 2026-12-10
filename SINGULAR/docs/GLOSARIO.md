# Glosario

Términos en español con su equivalente en inglés cuando se usa en filings o en el código.

## Valoración y resultados

| Término | Significado |
|---|---|
| **UPA** (EPS) | Utilidad por acción. UPA diluida = utilidad neta / acciones diluidas |
| **UDM** (TTM) | Últimos doce meses |
| **PO** | Precio objetivo a 12 meses. En Singular: `PO = UPA × múltiplo` |
| **P/U** (P/E) | Precio / UPA. «UDM» usa la UPA de los últimos doce meses; «forward» la del año siguiente |
| **PEG** | P/U dividido entre el crecimiento esperado de UPA (%) |
| **FCF** (flujo libre) | Flujo de operación (CFO) menos CAPEX |
| **FCF yield** | FCF / capitalización de mercado |
| **CAPEX** | Inversión en activos fijos |
| **EBITDA** | Utilidad antes de intereses, impuestos, depreciación y amortización |
| **VE/EBITDA** (EV/EBITDA) | Valor de empresa (capitalización + deuda neta) / EBITDA |
| **Deuda/EBITDA** | Apalancamiento; el Conviction Score premia < 2x |
| **ROIC** | Retorno sobre capital invertido; el score premia > 15 % |
| **Capitalización** | Acciones × precio |
| **Valuación inversa** | Qué crecimiento o múltiplo implica el precio actual |
| **Margen de seguridad** | Diferencia entre valor estimado y precio |
| **Escala larga** | En español 1 billón = 10^12 (distinto de «billion» en inglés = 10^9) |
| **UDM vs. año fiscal (FY)** | FY27 puede terminar en enero 2027 (según la empresa) |
| **e** | Sufijo de estimación (p. ej. 2027e) |

## Fuentes y documentos

| Término | Significado |
|---|---|
| **SEC / EDGAR** | Regulador de EE. UU. y su base pública de filings |
| **10-K / 10-Q** | Reporte anual / trimestral |
| **8-K** | Reporte de eventos (resultados, cambios de dirección, etc.) |
| **20-F / 6-K** | Equivalentes de emisores extranjeros |
| **companyfacts / submissions** | APIs de SEC de datos XBRL y de lista de filings |
| **Accesión** | Identificador único de un filing |
| **Form 4** | Operaciones de insiders |
| **10b5-1** | Plan preprogramado de ventas de un insider; reduce la lectura de «venta por información» |
| **13G / 13F** | 13G: participación >5 % de un inversionista pasivo; 13F: posiciones trimestrales de grandes gestores |
| **Proxy (DEF 14A)** | Documento para la junta: propiedad, compensación, gobierno |
| **ICFR** | Control interno sobre reporte financiero; una debilidad material es señal de alerta |
| **Guía** | Pronóstico emitido por la empresa (`company_guidance`) |
| **Consenso** | Promedio/mediana de estimaciones de analistas (`consensus`) |
| **MD&A** | Discusión y análisis de la administración |

## Capital y mercado

| Término | Significado |
|---|---|
| **ASR** | Acuerdo de recompra acelerada de acciones |
| **Recompra / dilución** | Reducción / aumento del número de acciones; se comparan |
| **Insider** | Directivo, consejero o dueño de >10 % |
| **SMA50 / SMA200** | Media móvil simple de 50 / 200 sesiones |
| **RSI14 (Wilder)** | Índice de fuerza relativa de 14 sesiones |
| **Beta** | Sensibilidad frente a un índice (`gbm_model.beta_corr`) |
| **Drawdown** | Caída desde un máximo previo |
| **Intradía vs. cierre** | El último precio solo es cierre si el mercado ya cerró |

## Método Singular

| Término | Significado |
|---|---|
| **Conviction Score** | Puntaje 0–100 (calidad 80 + descuento 20) que ordena evidencia; **no es una probabilidad**. Sin dato = 0 |
| **Filtro inicial** | Cuatro preguntas previas: cuota, márgenes, insiders, ejecución de guía |
| **Escenarios** | Bajista / base / alcista a 12 meses con probabilidades de juicio propio (suman 100) |
| **Zona** | Rango de precios donde se consideraría comprar, con una condición |
| **Tramo** | Porción de la posición máxima asignada a una zona (A/B/C); hipotético, no ejecutado |
| **Posición máxima** | Peso máximo de la cuenta para esa acción, por juicio de riesgo |
| **Regla de siete** | Máximo siete acciones individuales en cartera |
| **Pre-mortem** | Imaginar que la tesis fracasó y explicar por qué |
| **Lynch** | Clasificación: crecimiento lento, estable, rápido, cíclica, recuperación, activos ocultos |
| **Círculo de competencia** | Entiendo / a medias / no entiendo el negocio |
| **Foso** | Ventaja competitiva: débil/moderado/fuerte |
| **Sin dato** | Marca de ausencia de dato; aporta 0 puntos y nunca se interpola |
| **Ledger** | Registro por campo: valor, periodo, categoría (`reported`, `company_guidance`, `consensus`, `own_estimate`, `derived`), fuente, fecha, cálculo |

## Reporte y motor

| Término | Significado |
|---|---|
| **Matriz de bloques** | Lista de 73 bloques obligatorios en nueve páginas (`gbm_blocks.MATRIX`) |
| **Bloque** | Fragmento HTML con nombre, p. ej. `grafica_zonas` |
| **`n/a`** | Bloque que no aplica: conserva título y motivo (`G.na`) |
| **Esqueleto** | `build_template.py`: reporte ejecutable con datos ficticios del que se parte |
| **Nota de control** | Documento de entrega con fuentes, aserciones y la matriz ✓ / n/a |
| **Modo** | Comprar, mantener o actualizar |
| **HALF** | Envoltura de ≈250 pt para SVG de media columna |
| **Módulo opcional** | Bloque extra no incluido en la matriz (comparativa, drawdown, 13F…) |
| **GBM** | Casa de bolsa cuyo estilo editorial inspira el formato; **los reportes no son de GBM** |
| **Singular Research** | Nombre del proyecto y del motor |
