# Página 8 estándar — «Análisis personal y decisión» (v2.3)

Condensado de la sección «Página 8 estándar» del estándar v2.3 (`estandar_v2_3.md`) más la forma de calcular tramos y posición máxima. Los bloques de la página 8 son los 11 de `gbm_blocks.MATRIX[8]`: `historia_vboveda, filtro, conviction_score, tecnico, encaje_cartera, mapa_entrada, grafica_zonas, posicion_maxima, salida_total_parcial, sesgos, decision`. Ninguno puede faltar; si no aplica se deja el título y `n/a: motivo` (`G.na`).

## Disposición

| Columna izquierda (en este orden) | Columna derecha (en este orden) |
|---|---|
| 1. **Historia en la bóveda / el usuario**: qué notas o cortes existen y si hay posición. Sin posición se dice; no se inventan pesos. | 1. **Mapa de precios de entrada**: tabla zona, precio y % vs hoy, P/U UDM y forward, retorno base/esperado, retorno bajista/alcista, condición; fila «Hoy». |
| 2. **Filtro inicial**: tabla criterio/resultado. | 2. **Gráfica de zonas** (`zone_chart`, envuelta en `HALF()`): franjas A/B/C con etiqueta `Tramo X · US$precio` y líneas de precio de hoy, PO base, bajista y alcista. **Siempre aparece.** |
| 3. **Conviction Score**: tabla criterio/evidencia/puntos, total sobre 100 y la frase «no es probabilidad». | 3. **Posición máxima y plan por tramos**: % de la cuenta, dólares, reparto y por qué ese máximo. Hipotético y no ejecutado. |
| 4. **Técnico**: precio vs SMA50/SMA200, RSI14, distancia al máximo; aclarar si el técnico es o no la razón de la decisión; gráfica de precio + SMA50 + SMA200. | 4. **Encaje en la cartera**: pesos, regla de siete acciones, efectivo. |
| 5. **Sesgos y confianza**: tres sesgos nombrados contra la decisión concreta y nivel de confianza. | 5. **Salida** (total y parcial). 6. **Caja de decisión**: acción, precio de la primera zona y cuándo revisar. |

## Los tres modos (solo cambia la página 8; el resto del reporte no)

- **Comprar (sin posición):** zonas A/B/C nuevas con retorno por zona, posición máxima y tramos. El titular de la página 1 dice ESPERAR o COMPRAR con la zona.
- **Mantener (posición existente):** las zonas son las del plan vigente citadas **sin modificar**; peso actual frente a umbrales; qué haría subir o bajar el peso.
- **Actualizar tras un evento (resultados, 10-Q, fallo):** conservar el reporte previo, añadir sección «Actualización» (qué cambió), historial de versiones y veredicto vigente; las zonas son las vigentes tras el evento; no se borran las cifras anteriores sin registrarlas.
- En cualquier modo el mapa de precios y la posición máxima aparecen al menos como resumen; si no hay decisión de compra se explica por qué. Si no hay zonas calculables, tabla y gráfica llevan `n/a: motivo`.

## Cómo se calculan

**Zonas (precios).** Salen del análisis de valuación (p. ej. múltiplo objetivo × UPA, o retorno base mínimo exigido). Deben ser descendentes A > B > C y menores que el precio de hoy (si no, la acción ya está en zona y se dice). Para cada una: `gbm_model.entry_zone(price, po, exp_price, bear, bull, ttm_eps, fy1_eps, fcf, shares_m, now)` devuelve retorno base `PO/precio − 1`, retorno esperado `esperado/precio − 1`, retornos bajista/alcista, P/U UDM y forward, FCF yield y distancia vs hoy.

**Tramos (%).** Se reparte la posición máxima entre las zonas, con más peso donde el retorno esperado es mayor o el riesgo menor (el reporte de referencia usó 2.5 % / 2.5 % / 3.0 % sobre un máximo de 8 %). Aserción: `sum(tranches_pct) == max_pct`.

**Posición máxima (%).** Decisión del analista justificada por calidad (Conviction Score), beta y correlación con las posiciones existentes, litigios o riesgos abiertos y descuento frente a su valor. Se expresa en % de la cuenta, con un umbral de revisión si el peso sube por apreciación (p. ej. 12 %).

**Posición máxima (US$).** `max_usd = max_pct / 100 × cuenta`, donde `cuenta = total + depósitos comprometidos` (dato del usuario con fecha). Cada tramo: `tranche_usd = tramo_pct / 100 × cuenta`. Aserción: dólares = % × cuenta. Si no hay dato de la cuenta se escribe «sin dato» y solo se da el %.

**Encaje con la regla de siete acciones.** Contar las acciones actuales de la cartera (`portfolio.stocks`) frente al límite (`portfolio.limit = 7`). Si la entrada excede el límite hay que decir qué posición saldría (criterio: la más débil por tesis, no por tamaño) o que la decisión es del usuario y no se propone. Indicar el efectivo disponible, si está reservado a otra compra y si la entrada depende de capital nuevo. Sin captura de cartera: «sin dato», sin pesos ficticios.

## Checklist de la página 8

- [ ] 11 bloques presentes (o `n/a: motivo`); la gráfica de zonas siempre.
- [ ] Modo declarado (comprar/mantener/actualizar) y zonas coherentes con ese modo.
- [ ] Zonas A > B > C; retornos por zona calculados con `entry_zone`, no escritos a mano.
- [ ] Tramos suman el máximo; dólares = % × cuenta; marcados «no ejecutado».
- [ ] Conviction Score suma ≤ 100, con evidencia por criterio y la frase «no es probabilidad».
- [ ] Técnico con SMA50/200 y RSI14 y aclaración de si fundamenta la decisión.
- [ ] Tres sesgos nombrados + confianza; salida total y parcial definidas.
- [ ] Encaje con regla de siete explícito; pesos solo si hay dato fechado.
- [ ] Caja de decisión con acción, precio de la primera zona y fecha/evento de revisión.
- [ ] Ningún movimiento se presenta como ejecutado.
- [ ] Sin texto bajo el pie de página.
