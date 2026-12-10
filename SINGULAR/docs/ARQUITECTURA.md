# Arquitectura de Singular Research

> Estándar de referencia: plantilla de reporte tipo GBM **v2.3** (nueve páginas). El código del motor fue extraído de la v2.2 y todavía lo declara así en sus docstrings (ver [Incoherencias conocidas](#incoherencias-conocidas-estándar-vs-código)).

## 1. Visión

**Singular Research es un motor reproducible que convierte fuentes primarias (SEC/EDGAR, Yahoo Finance, consenso de analistas) en un reporte de acciones de nueve páginas** (PDF carta vertical + HTML autocontenido + JSON de datos + nota de control).

Principios:

1. **Reproducible:** con los mismos archivos en `data/` y el mismo código, el reporte sale igual.
2. **El JSON es la única fuente de cifras.** Nada se teclea a mano en el HTML/SVG final.
3. **Honestidad de datos:** lo que no se tiene se escribe **sin dato**; no se interpola, no se completa de memoria.
4. **Estructura verificable:** 73 bloques obligatorios en nueve páginas; el ensamblado **falla** si falta uno.
5. **Dependencias mínimas:** Python estándar, HTML/SVG escritos por código y Chrome headless para el PDF.
6. **Uso personal y educativo.** No es asesoramiento financiero. Las probabilidades, zonas de entrada y posiciones máximas son juicio propio, no calibrado.

## 2. Flujo de datos

```mermaid
flowchart LR
    A[Fuentes primarias<br/>SEC companyfacts, submissions, 8-K/10-K/10-Q<br/>Yahoo Chart 10y, consenso] --> B[collect_template.py<br/>insiders_template.py]
    B --> C[(data/<br/>*_chart.json, *_facts.json,<br/>insiders.json, sa_forecast.html)]
    C --> D[model_TK.py<br/>usa gbm_model]
    D --> E[(data/TK_input.json<br/>ÚNICA fuente de cifras + ledger)]
    E --> F[build_TK.py<br/>usa gbm_lib + gbm_blocks]
    F --> G[HTML autocontenido<br/>SVG en línea, fuente incrustada]
    G --> H[Chrome headless<br/>--print-to-pdf]
    H --> I[PDF 9 páginas]
    I --> J[pdftoppm + revisión visual<br/>matriz_control + aserciones]
    J --> K[Entrega: PDF + HTML + JSON + nota de control]
```

Versión ASCII:

```
fuentes -> collect -> data/*.json -> model_TK.py -> TK_input.json -> build_TK.py -> HTML/SVG
                                                                                       |
        entrega <- verificación (matriz, aserciones, 9 págs visuales) <- PDF <- Chrome headless
```

Etapas:

| Etapa | Qué hace | Salida |
|---|---|---|
| Collect | Descarga precios (Yahoo Chart 10 años), companyfacts y submissions de SEC (empresa y pares), consenso; clasifica Forms 4 | `data/*` |
| Model | Calcula técnico, retornos, beta, P/U histórico, escenarios, zonas, Conviction Score; transcribe cifras de resultados con aserciones | `data/<tk>_input.json` |
| Build | Una función por página devuelve `{bloque: html}`; `assemble()` valida y une | HTML |
| PDF | Chrome headless `--headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf` | PDF |
| Verificación | `verify_document`, aserciones aritméticas, `pdftoppm -r 110` y revisión página por página | nota de control |
| Entrega | PDF, HTML, JSON y nota de control coinciden tras la última edición | `reportes/<empresa>_<fecha>/` |

## 3. Módulos del motor (`motor/`)

| Archivo | Responsabilidad | Funciones clave |
|---|---|---|
| [`collect_template.py`](../motor/collect_template.py) | Descarga datos primarios. Uso: `python collect_template.py TICKER CIK10 PAR:CIK --out RUTA/data`. Re-ejecutable | `get`, `main` |
| [`insiders_template.py`](../motor/insiders_template.py) | Clasifica Forms 4 (S venta, P compra, M ejercicio, F retención, G donación; `tenb5_1` si el footnote cita 10b5-1) y escribe `insiders.json`. Uso: `python insiders_template.py TICKER CIK_SIN_CEROS DESDE DATA_DIR` | script |
| [`gbm_model.py`](../motor/gbm_model.py) | Datos y cálculo reutilizables, sin datos de ninguna empresa. Se configura con `M.DATA = Path(...)` | `chart`, `completed`, `sma_series`, `rsi_wilder`, `tech_block`, `returns`, `beta_corr`, `drawdown_episodes`, `eps_annual`, `pe_series`, `scen`, `expected`, `entry_zone`, `conviction_score`, `insiders_summary` |
| [`gbm_lib.py`](../motor/gbm_lib.py) | Presentación: helpers de formato, gráficas SVG, plantilla de página y CSS único | `init`, `page`, `tbl`, `ul`, `donut`, `hbars`, `combo_fcf`, `stacked_cum`, `multi_line`, `price_chart`, `rsi_chart`, `scen_bars`, `risk_matrix`, `spark_bars`, `rev_oi_chart`, `zone_chart`, `ratings_svg`, `na`, `make_css` |
| [`gbm_blocks.py`](../motor/gbm_blocks.py) | Matriz de 73 bloques y verificación | `MATRIX`, `TITLES`, `REQUIRED_TEXT`, `check`, `assemble`, `matriz_control`, `verify_document` |
| [`build_template.py`](../motor/build_template.py) | Esqueleto ejecutable con datos ficticios (`EJEMPLO`): `p1`…`p9` y `main` | copiar a `build_<tk>.py` |

Dependencia entre módulos:

```
build_<tk>.py ──► gbm_blocks ──► gbm_lib
      │                              ▲
      └──────────────────────────────┘
model_<tk>.py ──► gbm_model            (separado de la presentación: no importa gbm_lib)
```

`gbm_lib` carga la fuente IBM Plex (`data/plex-400.woff2`) y la incrusta en base64: el HTML no depende de la red.

## 4. El JSON como única fuente de cifras

Cada reporte nace de `data/<tk>_input.json` (el esquema de ejemplo está en `EJEMPLO` dentro de `build_template.py`: `meta`, `price`, `shares_m`, `po`, `po_eps`, `po_mult`, `segments`, `growth`, `scenarios`, `ratings`, `zones`, `score`…). Reglas:

- Tablas y gráficas se generan **desde** el JSON. Si una cifra aparece en el PDF, está en el JSON.
- `null` en el JSON se muestra como **sin dato**; nunca se interpola.
- Las cifras de resultados (8-K/10-K/10-Q) se **transcriben con aserciones** (suma de segmentos = total, trimestres = año, balance cuadra); el modelo no las infiere.
- Antes de renderizar se comprueba: `PO = UPA × múltiplo`, `potencial = PO/precio − 1`, capitalización = acciones × precio, mezcla de segmentos = 100 %, FCF yield = FCF/capitalización, retornos y ponderación de escenarios (`expected` exige probabilidades que suman 100). Las discrepancias se reportan, no se ocultan.

### Ledger de categorías

Cada campo del JSON debería declarar: valor y unidad, periodo, **categoría**, fuente, fecha de fuente/corte, cálculo y supuestos.

| Categoría | Qué es | Ejemplo |
|---|---|---|
| `reported` | Dato publicado por la empresa en un filing o comunicado | Ingresos T3 del 10-Q |
| `company_guidance` | Guía/pronóstico emitido por la empresa | Ingresos esperados del siguiente trimestre |
| `consensus` | Estimación agregada de analistas (con fecha y fuente) | UPA FY+1 de consenso, objetivo medio |
| `own_estimate` | Estimación o juicio propio | Escenarios, UPA base, probabilidades, zonas |
| `derived` | Cálculo determinista sobre otros campos | FCF yield, retornos, P/U, SMA/RSI |

> Nota: el estándar v2.3 define cuatro categorías (`reported`, `company_guidance`, `consensus`, `own_estimate`). `derived` es la quinta que adopta Singular; ver incoherencias. El código actual **no impone** el ledger: es convención que cada `model_<tk>.py` debe seguir.

## 5. Matriz de 73 bloques y verificación automática

`gbm_blocks.MATRIX` define, por página, los bloques obligatorios (12 + 7 + 8 + 9 + 8 + 6 + 8 + 11 + 4 = **73**).

| Pág. | Título | Bloques |
|---|---|---|
| 1 | Portada y tesis | kpis, titular, quien_es, resultados, dona_mezcla, barras_crecimiento, tesis, valuacion, riesgos, accion_sugerida, salida, cronologia |
| 2 | Ventajas, barreras y flujo libre | ventajas, barreras, donde_crece, flujo_libre_grafica, fcf_acumulado, compromisos_fuera_balance, calidad_utilidades |
| 3 | Valuación | callout_po, que_descuenta, pu_historico, comparables, sensibilidad, segundo_metodo, valuacion_inversa, retorno_por_precio |
| 4 | Información financiera | ficha_accion, retornos, multiplos, balance, estimados, puente_flujo, accionistas, insiders, recompras_deuda |
| 5 | Consenso, precio y alcance | consenso_texto, recomendaciones, grafica_precio_ancho, revisiones, consenso_vs_propio, reaccion_eventos, banda_marca, declaraciones |
| 6 | Negocio y salud financiera | resumen_negocio, salud_financiera, trimestres, ultimo_trimestre, deuda_balance, graficas_trimestrales |
| 7 | Macro, riesgos y escenarios | vientos, catalizadores, mapa_riesgos, matriz_pxi, alcista_bajista, premortem, escenarios_tabla, escenarios_grafica |
| 8 | Análisis personal y decisión | historia_vboveda, filtro, conviction_score, tecnico, encaje_cartera, mapa_entrada, grafica_zonas, posicion_maxima, salida_total_parcial, sesgos, decision |
| 9 | Metodología, fuentes y declaraciones | metodologia, fuentes, divergencias, declaraciones_finales |

Verificación en tres capas:

1. **`check(blocks_by_page)`** devuelve `(faltantes, n_a)`. Un bloque ausente o vacío es faltante; uno cuyo HTML contiene `class="note">n/a:` y tiene menos de 6 caracteres `<` se cuenta como n/a (lo produce `G.na(titulo, motivo)`).
2. **`assemble(...)`** llama a `check` y lanza `ValueError('Bloques obligatorios faltantes (v2.2): ...')` si falta alguno; si no, une los bloques en orden de `MATRIX` más extras (módulos opcionales se aceptan) y envuelve cada página con `G.page`.
3. **`verify_document(doc_html)`** exige los dos textos obligatorios (`REQUIRED_TEXT`): la leyenda de IA/marca y la declaración de uso personal y educativo.

`matriz_control(blocks)` produce la tabla Markdown `| Pág. | Bloque | Estado |` con ✓ / n/a / FALTA, que se pega en la nota de control del reporte.

Regla: **un bloque que no aplica no se borra**; se deja el título y `G.na(titulo, motivo)`.

## 6. Decisiones de diseño y alternativas descartadas

| Decisión | Alternativas descartadas | Motivo |
|---|---|---|
| **HTML + SVG escritos por código** (`gbm_lib`) | Librerías de gráficas (matplotlib, Plotly, Chart.js, D3) | Control exacto de tamaño y tipografía en carta; SVG vectorial nítido en PDF; sin dependencias ni JavaScript en tiempo de render; salida determinista; cada serie se traza desde el JSON |
| **Chrome headless** para el PDF (`--print-to-pdf`) | wkhtmltopdf, WeasyPrint, ReportLab | Renderizado moderno y fiel de CSS/SVG (`@page`, fuentes incrustadas); wkhtmltopdf usa un WebKit antiguo y está descontinuado. Se acepta depender de Chrome |
| **Fuente incrustada en base64** (IBM Plex) | Fuente del sistema o CDN | Reproducible sin red ni instalación |
| **No interpolar «sin dato»** | Rellenar huecos con el último valor o con promedios | Un hueco visible es información; copiar cifras de otro periodo falsea la serie (el estándar lo prohíbe) |
| **Matriz de bloques con falla dura** | Lista de verificación manual | Los reportes anteriores omitieron bloques sin que nadie lo notara; ahora `assemble` lo impide |
| **Esqueleto único** (`build_template.py`) | Partir del reporte de otra empresa | Evita arrastrar estructura o texto de otra emisora |
| **SEC EDGAR como fuente primaria** | Agregadores de fundamentales | Trazabilidad por documento, periodo y sección |
| **JSON → HTML, no HTML editado a mano** | Parches sobre el HTML final | Cifras auditables; tablas, gráficas y JSON no divergen |
| **Sin ornamentos** | Gráficas decorativas | Solo gráficas definidas en el estándar |
| **Probabilidades y zonas como juicio explícito** | Presentarlas como modelo calibrado | No hay base para calibrarlas; se declaran como `own_estimate` |

## 7. Trampas conocidas

- Los SVG de media columna (dona, zonas, escenarios, matriz de riesgos, recomendaciones) ocupan 100 % del ancho: envolver con `HALF()` (≈250 pt). Los de página completa (precio, FCF) no.
- `multi_line` etiqueta la mediana con `hline_label`: parametrizar con el nombre de la empresa.
- Usar las **mismas fechas** para el P/U de la empresa y los pares (`pe_series`).
- El último precio solo es «cierre» si `regularMarketTime` es posterior al cierre del mercado.
- Python con `-I` ignora el directorio actual: `build_template.py` añade su carpeta a `sys.path`.
- La API de SEC pide un `User-Agent` con contacto: `collect_template.py` usa uno genérico; no poner datos personales.

## 8. Incoherencias conocidas (estándar vs. código)

1. **Versión:** estándar v2.3; el código (`gbm_blocks`, `gbm_lib`, `gbm_model`, `collect_template`) dice v2.2 en docstrings y en el mensaje de `ValueError`.
2. **«47 bloques»:** el docstring de `build_template.py` dice «47 bloques obligatorios»; la matriz real tiene 73.
3. **Marca:** el código imprime «Vboveda Research» (cabecera, banda de marca, declaración); el proyecto se llama Singular Research. El texto obligatorio del estándar menciona «Vboveda Research (o la que el usuario indique)».
4. **Ledger:** el estándar define 4 categorías; Singular añade `derived`. Ningún módulo valida el ledger.
5. **Pie de página:** `gbm_lib.page` imprime una versión abreviada de la declaración; el texto completo obligatorio se exige solo en la página 9 (`verify_document`).
6. **Título de la página 8:** el estándar la llama «Decisión personal» en el orden de páginas y «Análisis personal y decisión» en la v2.3; el código usa esta última.
7. **Sin dato:** el estándar exige mostrar `null` como «sin dato»; el código solo lo aplica en `conviction_score` (0 puntos) y en `G.na`; no hay formateo global de `None`.
