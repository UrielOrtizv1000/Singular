# Plantilla de reporte tipo GBM — estándar v2.3 (nueve páginas)

> Copia fiel del estándar de la bóveda (versión 2.3, actualizada 2026-12-09), sin frontmatter ni wikilinks, para que el repositorio no dependa de la bóveda. En caso de divergencia manda la bóveda; al cambiar el estándar, volver a copiar. Las referencias a notas de la bóveda aparecen como texto plano.

> **Vigente desde 2026-12-04 para documentos tipo `gbm`.** Complementa y amplía el método financiero de Metodo vigente analisis de acciones 2026-12-04; no lo sustituye. Los cinco primeros folios siguen la estructura editorial observada en `MU_PO_2027.pdf`; las páginas 6–9 añaden el análisis personal y metodología. El PDF es solo referencia visual: no reutilizar cifras, opiniones, nombres, frases, logo, datos de contacto ni texto legal del emisor del PDF.

## Historial de versiones

- **2.3 — 2026-12-09:** la **gráfica de zonas de entrada** (tramos A/B/C como franjas con las líneas de precio actual, PO base, bajista y alcista) pasa a ser estándar en **todos** los modos y reportes, y la página 8 «Análisis personal y decisión» queda fijada como página estándar (orden y contenido abajo). Origen: reporte AAPL 2026-12-09.
- **2.2 — 2026-12-09:** se añade la **matriz de bloques obligatorios por página**, las variaciones permitidas por empresa y por modo (comprar, mantener, actualizar), la regla de construcción desde un esqueleto único y las reglas de tamaño y relleno. Motivo: el reporte de AAPL salió con la estructura del de MELI y omitió bloques que el de NVDA sí traía (flujo libre, «dónde crece», compromisos, gráfica de precio a todo el ancho). Las páginas siguen siendo las de 2.1; solo se precisa qué no puede faltar.
- **2.1 — 2026-12-04:** se registraron medidas tipográficas y colores observados directamente en el PDF; se corrigió la prueba para usar un gráfico combinado ventas/FCF/CAPEX y FCF acumulado apilado, series trazadas desde JSON, fechas visibles y escenarios con etiquetas de probabilidad/retorno. Se añadieron resultados de comparación visual y limitaciones en Control demostracion plantilla GBM 2026-12-04.
- **2.0 — 2026-12-04:** primera estructura de nueve páginas y requisitos de datos, cálculo, marca y fuentes. El demo 2.0 inicial no se considera aprobado; se conserva como antecedente.
- **1.0 — 2026-11-26:** especificación anterior de cinco páginas, conservada en Plantilla de reporte fundamental. No usarla como estructura vigente para nuevos reportes de nueve páginas.

## Entrega y marca

- Comando: `TICKER gbm` = reporte completo en PDF de **nueve páginas carta vertical**, HTML autocontenido y archivo JSON de datos. `TICKER gbm datos` = JSON y tablas, sin PDF.
- Mantén evidencia fechada, fuentes y cálculos; los datos declarados, guía, consenso y estimación propia deben distinguirse en el archivo de datos.
- Marca propia: **Singular Research** por defecto en este repositorio (configurable con `meta['brand']`; en la bóveda original, «Vboveda Research»). Texto obligatorio: **«Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.»** No uses logo GBM, autores/contactos, texto legal de GBM, ni afirmes que GBM elaboró el reporte.
- Las fechas visibles pueden usar `Mes DD, YYYY`; datos y frontmatter mantienen ISO `AAAA-MM-DD`. Montos USD con `US$`, miles con coma, decimales con punto, porcentajes con un decimal y múltiplos con `x`. Años en orden cronológico; `e` identifica estimaciones.
- En español usa escala larga (`1 billón = 10^12`). No uses lenguaje o cifras del ejemplo Micron en informes de otras emisoras.

## Diseño medido de la referencia

Base observada: cinco páginas de 612 × 792 pt (carta), márgenes laterales ~28 pt, repetición de fecha/etiqueta de sección/marca y número de página inferior derecho. Tipografía sans-serif ligera para titular y compacta para cuerpo. El PDF fuente contiene cinco páginas; las secciones adicionales son extensión propia, no parte del original.

| Token/elemento | Especificación v2 |
|---|---|
| Fondo | Blanco |
| Teal primario observado | `#006A7C` (acento/títulos principales) |
| Azul de gráficas y cabeceras medido | `#3E5DA8` (RGB del PDF: 0.243, 0.365, 0.658) |
| Teal de etiquetas medido | `#006A7C` |
| Turquesa/verde medido | `#2AB09E` |
| Coral de series medido | `#E07C44` |
| Rojo de series medido | `#A43A43` |
| Azul marino de series medido | `#1A2740` |
| Verde apagado de series medido | `#6F927D` |
| Lavanda de barras/filas medida | `#B5B9DF` |
| Gris de filas/bandas medido | `#E3E3E3` |
| Gris de contacto aproximado | `#EDEDED` |
| Gris claro del panel de portada | `#F4F6F8` |
| Campo azul pálido de tabla | `#ECEEF8` |
| Fuente de trabajo | IBM Plex Sans variable, métrica similar a la sans del original; el archivo incrustado se observó como familia GBMSans (Regular/Medium/Bold) y no se reutiliza |
| Titular de portada | sans ligera ~27–30 pt; cuerpo original ~7–8 pt, tablas compactas ~5.5–7 pt. En páginas nuevas, no reducir hasta perder legibilidad |
| Header/footer | fecha a la izquierda; píldora `<marca> | Global Equities`; marca propia a la derecha; `| n` al pie |
| Página 1 | dos columnas; panel gris claro redondeado en columna derecha; dona/mezcla de segmentos y geografías en izquierda |
| Página 2 | ventajas arriba en dos columnas; barreras de entrada y FCF a todo el ancho; dos gráficas FCF abajo |
| Página 3 | explicación de valuación; serie histórica de múltiplos; tabla de comparables; matriz de UPA × múltiplo con caso base resaltado |
| Página 4 | tablas densas de acción, múltiplos, estimados y flujo a la izquierda; derechos y principales accionistas a la derecha |
| Página 5 | consenso; precio y objetivo; banda editorial propia; declaraciones originales y alcance |

Los valores de color son valores muestreados del PDF, no colores de marca autorizados. Revalidarlos al cambiar de referencia. La fecha de la página 4 del ejemplo aparece duplicada/solapada en la extracción y en la imagen; la plantilla debe mostrar la fecha una sola vez.

## Orden exacto de nueve páginas

### 1. Portada y tesis
Empresa/ticker; perspectiva positiva/neutral/negativa; precio objetivo y año, potencial, capitalización y precio actual; titular de tesis; “¿Quién es X?”; dona de ventas por segmento y geografía; clientes; panel gris con tres tesis, valuación y cinco riesgos. Cifras de mezcla deben sumar 100% o quedar explícitamente incompletas.

### 2. Ventajas y economía
Ventajas competitivas; dos barras horizontales de participación por segmento relevante (empresa destacada); barreras; evolución FCF: barras de ingresos + línea FCF y etiquetas CAPEX/ventas por año; FCF acumulado como % de capitalización frente a línea de valor de mercado. Años históricos y estimados diferenciados. Si serie comparable no existe, tabla sustituta y aviso.

### 3. Valuación
Titular con PO y fórmula económica (UPA sostenible × múltiplo); contexto de qué descuenta el mercado; gráfica histórica de múltiplos comparables/mediana con anotación de periodos atípicos; tabla P/U empresa/pares y años; matriz de múltiplos × UPA en orden cronológico, celda del caso base resaltada. El valor del titular debe reconciliarse con la celda base.

### 4. Información financiera
Izquierda: ficha bursátil y rendimientos 1M/3M/6M/1A/3A/5A; múltiplos actuales y estimados; estimados financieros (ingreso, cambio, utilidad operativa/margen, EBITDA/margen, utilidad neta/margen); puente de flujo (EBITDA, capital de trabajo, intereses, impuestos, otros, CFO, CAPEX, FCF, dividendos y deuda neta) con unidades/nota. Derecha: series accionarias/derechos y tabla de principales accionistas más total en circulación. Fechas antiguas no se completan copiando cifras del último periodo.

### 5. Consenso y alcance
Consenso fechado: número de analistas, promedio/mediana y distribución por recomendación; gráfico de rendimiento de la acción y precio objetivo, con fecha del último objetivo. Bloque editorial de marca propia y declaración original de propósito, limitaciones, riesgos, fuentes y fecha de corte. Sin autores ni contactos de terceros.

### 6. Negocio y salud financiera
Resumen de modelo/segmentos, clasificación Lynch, círculo de competencia y foso; últimos cuatro trimestres vs. consenso/guía; bandera mejorando/estable/deteriorando explicada; crecimiento de ingresos y márgenes; FCF frente a deuda neta. Toda serie tiene título, unidad, fecha y fuente.

### 7. Macro, riesgos y escenarios
Vientos de cola/contra, riesgos regulatorios y macro, catalizadores fechados y con signo; mapa de cinco riesgos probabilidad × impacto; caso alcista/bajista con supuestos y probabilidad conjunta cuando se pueda defender; escenarios bajista/base/alcista, precio/retorno/probabilidad y retorno esperado ponderado.

### 8. Análisis personal y decisión
Filtro inicial; Conviction Score desglosado (calidad 80 + descuento 20); técnico (precio y SMA50/200, RSI); tesis Vboveda vs. evidencia; pesos de cartera antes/después y regla de máximo siete; chequeo de sesgos; zonas ideal, máximo, invalidación, tramos, recorte y recompra; métrica a vigilar próximo trimestre; confianza y qué cambiaría la opinión. Sin captura/posición actual, indicar sin dato; no crear pesos ficticios.

### 9. Metodología, fuentes y declaraciones
Pasos efectivamente aplicados, Conviction Score y fórmula, método de valoración/zonas, fuente y fecha de cada filing y dato de mercado, divergencias, estimaciones/consenso, campos sin dato, corte y limitaciones. Declaración obligatoria: **«Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.»** Añadir la leyenda de autoría IA/marca de Vboveda de arriba.

## Matriz de bloques obligatorios (v2.2, vigente en v2.3)

**Regla:** todo reporte lleva **todos** los bloques de esta matriz, en su página. Lo que cambia por empresa es el *contenido* del bloque, no su existencia. Si un bloque no aplica, se deja el título y una línea `n/a: motivo` (nunca se omite en silencio). Cada reporte registra en su nota de control la matriz con ✓ / n/a por bloque.

| Pág. | Bloques obligatorios (en orden) | Qué varía por empresa |
|---|---|---|
| 1 | Franja de cuatro KPI (PO, potencial, capitalización, precio); titular de tesis; «¿Quién es X?» con ejemplo concreto; resultados del último periodo; dona de mezcla de ventas + segunda distribución (geografía o clientes); barras de crecimiento por segmento; panel: tres tesis, valuación, cinco riesgos, caja de acción sugerida, **«Qué rompería la tesis (salida)»**, cronología reciente con cierres | Qué segmentación se usa; el cuarto punto de salida (propio) |
| 2 | Ventajas competitivas; barreras de entrada; **«Dónde crece»** (barras por plataforma, categoría o país; sustituto de cuota de mercado, con aviso); **evolución del flujo libre** (barras de ventas + línea de FCF con CAPEX/ventas y FCF acumulado como % de la capitalización); tabla de **compromisos y exposición fuera de balance** (suministro, arrendamientos, garantías, deuda nueva); indicadores de calidad de utilidades | Tablas del sector (cartera de crédito en fintech, backlog en software, etc.) se **añaden**, no sustituyen. Título fijo: «Ventajas, barreras y flujo libre» |
| 3 | Callout de PO con fórmula; «qué descuenta el mercado»; P/U histórico con pares (mediana indicada en texto); tabla de comparables; matriz de sensibilidad UPA × múltiplo con caso base resaltado; segundo método (FCF/valor de empresa o valor en libros); valuación inversa; **retorno a 12 meses por precio de entrada** | Pares elegidos; segundo método según el sector |
| 4 | Ficha de la acción y retornos; múltiplos; balance; estimados con consenso; puente de CFO a FCF; accionistas principales (13G/13F/proxy) con fecha; insiders con 10b5-1; recompras, dilución y deuda | Fuente de accionistas disponible |
| 5 | Consenso (texto + distribución de recomendaciones); **gráfica de precio a todo el ancho (≥ 540 × 150 unidades de viewBox, 12 meses)** con líneas de consenso, PO propio y mínimo de objetivos, y **marcas de los eventos clave y de las zonas de entrada** cuando existan; revisiones recientes; consenso vs. mi estimación; reacción del precio por evento; banda de marca; declaraciones y límites | Eventos marcados |
| 6 | Resumen de negocio y salud (bandera); últimos 4–8 trimestres; último trimestre línea por línea; deuda y calidad del balance; dos gráficas trimestrales (ventas y margen) | Segmentos/KPI operativos propios |
| 7 | Vientos de cola y de frente; catalizadores (máx. 3) con fecha y signo; mapa de riesgos + matriz P×I; caso alcista/bajista; pre-mortem; tabla de escenarios y gráfica de barras; retorno esperado ponderado | Los cinco riesgos y supuestos |
| 8 | Historia en Vboveda; filtro inicial; Conviction Score; técnico con gráfica; encaje en la cartera (regla de siete); **mapa de precios de entrada** (tabla y **gráfica de zonas, estándar en todos los reportes desde v2.3**); **posición máxima y tramos**; salida (total y parcial); sesgos y confianza; decisión | Ver modos abajo |
| 9 | Metodología aplicada; tabla de fuentes con fecha y accesión; divergencias y limitaciones; declaraciones obligatorias | — |

### Página 8 estándar: «Análisis personal y decisión» (v2.3)

Columna izquierda, en este orden: **Historia en Vboveda** (qué hay en la bóveda y si hay posición; sin posición se dice) → **Filtro inicial** (tabla criterio/resultado) → **Conviction Score** (tabla criterio/evidencia/puntos, total y la frase «no es probabilidad») → **Técnico** (precio vs SMA50/SMA200, RSI14, distancia al máximo, y la aclaración de si el técnico es o no la razón de la decisión) con gráfica de precio + SMA50 + SMA200 → **Sesgos y confianza** (3 sesgos nombrados contra la decisión concreta + nivel de confianza).
Columna derecha, en este orden: **Mapa de precios de entrada** (tabla: zona, precio y % vs hoy, P/U UDM y forward, retorno base/esperado, retorno bajista/alcista, condición; fila «Hoy») → **gráfica de zonas de entrada** (franjas A/B/C con etiqueta `Tramo X · US$precio`, líneas de precio de hoy, PO base, bajista y alcista; helper `zone_chart`) → **Posición máxima y plan por tramos** (porcentaje, dólares, reparto y por qué ese máximo) → **Encaje en la cartera** (pesos, regla de siete, efectivo) → **Salida** (total y parcial) → **caja de decisión** (acción, precio de la primera zona y cuándo revisar).
Reglas: la gráfica de zonas **siempre** aparece. En modo *mantener* las zonas son las del plan vigente de la bóveda citadas sin modificar; en modo *actualizar* son las vigentes tras el evento; en *comprar* son las nuevas. Si no hay zonas calculables, la tabla y la gráfica se dejan con `n/a: motivo`. Los tramos se presentan como hipotéticos y no ejecutados.

### Modos (qué cambia en la página 8, el resto no)

- **Comprar (sin posición):** mapa de entrada A/B/C con retorno por zona, posición máxima y tramos; el titular de la página 1 dice ESPERAR o COMPRAR con zona.
- **Mantener (posición existente):** plan vigente de la bóveda citado sin modificar, peso actual frente a umbrales, qué haría subir o bajar el peso.
- **Actualizar tras un evento (resultados, 10-Q, fallo):** conserva el reporte previo, añade sección «Actualización» con qué cambió, historial de versiones y el veredicto vigente; no se borra la versión anterior sin registrar sus cifras.
- En cualquier modo el mapa de precios y la posición máxima aparecen al menos como resumen; si no hay decisión de compra se explica por qué.

### Regla de construcción (evita derivar de otra empresa)

> **Código:** el esqueleto ejecutable y las librerías están descritos en Plantillas de codigo reporte GBM (`06 Sistema/Scripts/reporte_fundamental/gbm_v22/`): `gbm_blocks.assemble()` rechaza reportes a los que les falte un bloque de esta matriz.

1. El **esqueleto** es el reporte más completo vigente de la lista de abajo; se copia su estructura página por página y se cambian datos y texto. **No se parte del reporte de otra empresa con estructura distinta.** Esqueleto de referencia hoy: `reporte_fundamental/nvda_2026-12-09/build_nvda.py` (+ `model_nvda.py`) para páginas 1–9; los bloques propios de fintech/crédito de MELI y el mapa de entrada y retorno por precio de AAPL se **incorporan al esqueleto** cuando se reutilizan.
2. Los helpers (gráficas, tablas, CSS) viven en el esqueleto y se reutilizan; un helper con texto de otra empresa (p. ej. «Mediana NVDA») se parametriza antes de usarse.
3. Antes de renderizar, se compara la lista de bloques del reporte contra la matriz; después de renderizar, se revisa cada página contra la matriz, no solo contra «se ve bien».
4. Si un reporte aporta un bloque nuevo útil (p. ej. «retorno por precio de entrada»), se propone añadirlo a la matriz con fecha y versión; hasta entonces es módulo opcional.

### Tamaño y relleno

- Gráficas de página completa (precio, FCF) a todo el ancho; gráficas de media columna solo para distribuciones o series cortas.
- Cada página debe usar al menos ~85% del área de cuerpo; si sobra espacio se añade un módulo opcional (comparativa, drawdown, insiders, propiedad institucional, tabla sectorial), no se deja vacío.
- Ninguna página puede tener texto bajo la línea del pie.

### Módulos opcionales

Comparativa con pares, historial de caídas (drawdown), insiders extendido, propiedad institucional y 13F de inversionistas de referencia, tabla sectorial (crédito, backlog, suscriptores, flota, etc.), valuación inversa extendida.

## Datos, cálculos y gráficos

Cada reporte nace de un JSON que alimenta tablas y gráficas; nunca introducir cifras manualmente en HTML/SVG final. El ledger debe identificar por campo: valor/unidad, periodo, categoría (`reported`, `company_guidance`, `consensus`, `own_estimate` y, en Singular, `derived` = cálculo determinista sobre otros campos; `gbm_model.check_ledger` valida un ledger opcional), fuente, fecha de fuente/corte, cálculo y supuestos. `null` se presenta como **sin dato** en tablas/gráficas, nunca se interpola silenciosamente.

Antes de renderizar, comprobar automáticamente: `PO = UPA × múltiplo`; `potencial = PO/precio − 1`; capitalización = acciones × precio; suma de segmentos/geografías; márgenes, variaciones, FCF yield = FCF/capitalización, retornos y ponderación de escenarios. Reportar discrepancias, no ocultarlas. Gráficas llevan título, unidad, fuente/fecha. Si falta serie, sustituir por tabla y notificarlo. Solo gráficas definidas en esta especificación; no agregar ornamentales.

## Comandos y archivos

- `actualizar plantilla gbm`: revisar PDF/ejemplo folio por folio, medir paleta y geometría, comparar contra esta versión, archivar versión previa sin borrarla, renderizar test ficticio con marca EJEMPLO y registrar diferencias.
- `TICKER gbm`: PDF nueve páginas + HTML autocontenido + JSON + control de fuentes/cálculos dentro de carpeta ticker.
- `TICKER gbm datos`: JSON y tablas solamente.
- `TICKER gbm + módulo`: agregar comparativa, drawdown, insiders o propiedad institucional.

## Control de calidad de entrega

- [ ] 9 páginas exactas, en orden y carta vertical.
- [ ] **Matriz de bloques (v2.2/v2.3) completa**: cada bloque obligatorio presente o `n/a: motivo`, registrada en la nota de control.
- [ ] Construido desde el esqueleto vigente, no desde otro reporte con estructura distinta; gráficas de página completa a todo el ancho; páginas con ≥ ~85% de uso.
- [ ] Revisar las nueve páginas visualmente; páginas 1–5 junto a su referencia equivalente. No asumir que una imagen pequeña o el conteo de páginas prueba fidelidad.
- [ ] Todas las cifras tienen fuente/fecha o están explícitamente marcadas `e`, consenso o sin dato.
- [ ] Aritmética validada; JSON, tablas y gráficas coinciden.
- [ ] Fechas y cronología correctas; estimaciones identificadas.
- [ ] Sin texto, marcas, nombres, contactos, cifras ni opiniones copiadas del ejemplo.
- [ ] Lista de supuestos propios, diferencias no igualadas y limitaciones.
- [ ] PDF, HTML, JSON y nota de control coinciden tras la última edición.
