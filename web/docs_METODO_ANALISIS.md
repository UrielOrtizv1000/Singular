# Método de análisis (resumen)

> Resumen del «Método vigente de análisis de acciones» (vigente desde 2026-12-04). **Todo lo que sigue es análisis educativo con juicio propio. Las probabilidades, las zonas de entrada y la posición máxima son juicio, no calibrado ni consejo.** Cada análisis cierra con: «No soy asesor financiero; la decisión es tuya.»

## 0. Reglas de honestidad

- No se inventan datos ni se completan de memoria; toda cifra lleva fecha y fuente. Falta de dato: **sin dato**.
- Se separa **HECHO** (fuente), **ESTIMACIÓN** (cálculo/supuesto) y **OPINIÓN** (juicio). Con fuentes contradictorias se muestra el rango.
- Confianza baja/media/alta en las conclusiones importantes; se presentan caso alcista y bajista.
- Fuente primaria: SEC/EDGAR (10-K, 10-Q, 8-K; emisores extranjeros 20-F/6-K). Precio, consenso, RSI y medias requieren fuente de mercado y fecha.

## 1. Orden del informe

1. Resumen del negocio (clasificación Lynch; círculo de competencia).
2. Salud financiera (últimos cuatro trimestres vs. consenso/guía; bandera mejorando/estable/deteriorando).
3. Deuda y calidad (ROIC vs. costo de capital, FCF, recompras vs. dilución).
4. Posición competitiva y foso (débil/moderado/fuerte).
5. Filtro inicial.
6. Valoración.
7. Catalizadores y riesgos.
8. Tesis y pre-mortem.
9. Decisión y encaje.
10. Portafolio.
11. Técnico y confianza.

## 2. Filtro inicial

Cuatro preguntas: liderazgo o ganancia de cuota; márgenes estables/mejorando (o caída temporal explicada con números); compras insider con dinero propio y clasificación de ventas (incluida 10b5-1 cuando se pueda verificar); ejecución de guía. **Tres guías consecutivas por debajo del consenso = alerta roja.** Se distingue falta de consenso de incumplimiento de la guía propia. La ausencia de compras insider no implica venta.

## 3. Conviction Score (0–100)

Implementado en `gbm_model.conviction_score`. **Sin dato = 0 puntos.** El score ordena evidencia; **no es una probabilidad** ni reemplaza el juicio.

| Bloque | Criterio | Puntos |
|---|---|---|
| Calidad (80) | ROIC > 15 % | 20 |
| | FCF positivo y creciente | 20 |
| | Deuda/EBITDA < 2x | 20 |
| | Ingresos > 15 % anual | 20 |
| Descuento (20) | PEG < 1.5 | 10 |
| | Potencial al objetivo de consenso > 25 % | 10 |

Cada fila del reporte lleva evidencia, fecha y puntos. Si una métrica no aplica (p. ej. un banco sin EBITDA), se explica; no se maquilla.

## 4. Valoración con dos métodos

- **Método 1 (principal):** UPA sostenible × múltiplo de salida. En el reporte: `PO = UPA × múltiplo`, `potencial = PO/precio − 1`. Se contrasta con la historia de P/U de 5/10 años y pares con las **mismas fechas** (`pe_series`).
- **Método 2:** FCF/valor de empresa o valor en libros, según el sector. Más «valuación inversa»: qué crecimiento implica el precio actual.
- Se separan P/U UDM, año actual y próximo año con denominadores explícitos. Un estrés ilustrativo no se llama valor intrínseco.
- Sensibilidad UPA × múltiplo con el caso base resaltado; el titular debe reconciliar con esa celda.
- Se declaran supuestos, horizonte, tratamiento de dividendos y dilución; consenso y estimación propia van separados.

## 5. Escenarios y probabilidades

Tres escenarios a 12 meses (bajista / base / alcista), construidos con `gbm_model.scen`: ingresos × margen operativo + otros, impuestos, acciones y múltiplo dan UPA y precio; `expected` calcula el retorno ponderado y exige que las probabilidades sumen 100.

**Las probabilidades son juicio propio no calibrado.** No hay modelo estadístico detrás; si no se pueden defender precisión o inputs, el reporte lo dice. El retorno esperado es una consecuencia de esos juicios, no una predicción.

## 6. Mapa de zonas de entrada

Tramos A / B / C (precios decrecientes), calculados con `gbm_model.entry_zone` para cada precio candidato: retorno a PO base, retorno esperado, retorno bajista y alcista, P/U UDM y forward, FCF yield y distancia a hoy.

**Cómo se derivan** (juicio con verificaciones):

1. Se parte de los escenarios: precio base, bajista y alcista.
2. Se eligen precios candidatos donde el retorno esperado y la relación bajista/alcista justifican añadir; se contrastan con el P/U histórico (p. ej. la zona A no debe superar ~1.3× la mediana histórica, validado con aserción) y con soportes técnicos (SMA200, mínimo de 52 semanas).
3. Cada zona lleva una **condición** (tesis intacta, múltiplo máximo, revisar tesis antes de comprar).
4. La gráfica `zone_chart` muestra franjas A/B/C con líneas de precio actual, PO base, bajista y alcista; es estándar en todos los reportes desde la v2.3.

Las zonas son **hipotéticas y no ejecutadas**. El técnico decide **cuándo**, no **si**: arriba de la SMA200, contexto alcista; debajo, señal de esperar (no un veto fundamental). La invalidación fundamental se separa del precio técnico.

## 7. Posición máxima

Un porcentaje máximo de la cuenta repartido por tramos (p. ej. A/B/C). Se justifica por calidad (score), beta y correlación con otras posiciones, descuento y litigios o riesgos abiertos. Reglas de cartera: **máximo siete acciones individuales**; si se rebasa, se nombra qué posición cedería el lugar. No se agrega solo para bajar costo promedio: «¿la compraría hoy si no la tuviera?». Es un juicio de riesgo personal, no una recomendación; el reporte público de ejemplo no incluye saldos personales.

## 8. Condiciones de salida (qué rompería la tesis)

El bloque `salida` y `salida_total_parcial` fija, **antes** de comprar, qué invalida la tesis. Estructura estándar de tres condiciones comunes más una propia de cada empresa:

1. **Desaceleración** que rompa el caso base (umbral numérico, p. ej. ventas por debajo de X % durante dos trimestres).
2. **Manipulación contable futura** (reexpresiones, cambio de política que infla resultados, opinión de auditor distinta de limpia, debilidad material de control interno).
3. **Inestabilidad de dirección** (salida del CEO o CFO sin sucesión clara).
4. **Una condición propia** de la empresa (p. ej. una orden regulatoria que reduzca un margen clave por debajo de un umbral).

Se distingue salida **total** (tesis rota) de **parcial/recorte** (valoración exigente o peso excedido).

## 9. Sesgos

Se nombran tres sesgos contra la decisión concreta y se da el nivel de confianza. Lista base: anclaje al costo, aversión a perder, FOMO, confirmación, narrativa, recencia, efecto disposición y «comprar solo porque cayó». Se advierte si pesa más el precio bajo que la ejecución actual.

## 10. Pre-mortem

Pregunta fija: «Estamos en 2028 y perdí 40 %; ¿por qué?». Las respuestas alimentan riesgos, condiciones de salida y qué vigilar. Cada elemento de la tesis se marca cumple / en curso / rota, con fecha.

## 11. Catalizadores y riesgos

Máximo tres catalizadores de 3–12 meses con fecha (confirmada o estimada marcada) y signo (+/−). Cinco riesgos materiales (estructural, financiero, competitivo, narrativa/valoración, ejecución) con probabilidad cualitativa, impacto y umbral/señal; se grafican en la matriz probabilidad × impacto (`risk_matrix`).

## 12. Veredicto compacto

Ticker/modo; antecedentes; score; filtro; tesis; técnico; valoración; mapa de precios; acción sugerida; encaje; qué vigilar (máx. tres con fecha); qué cambiaría la opinión; confianza y motivo.

## Aclaración

Este método estructura la reflexión de un inversionista individual. **No es asesoramiento financiero, fiscal ni legal; no garantiza resultados.** Ver también [GLOSARIO.md](GLOSARIO.md).
