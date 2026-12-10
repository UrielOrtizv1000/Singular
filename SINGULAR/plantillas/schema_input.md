# Esquema de `data/<tk>_input.json`

Lo escribe `plantillas/model_template.py` (copiado como `model_<tk>.py`) y lo lee `build_<tk>.py`. Ejemplo ficticio completo: `schema_input.example.json` (series técnicas recortadas a 5 puntos). Regla v2.3: ninguna cifra se escribe a mano en el HTML/SVG; todo sale de este JSON. `null` se muestra como **sin dato**, nunca se interpola.

**Unidades:** US$ millones salvo indicación; acciones en millones; UPA y precios en US$; porcentajes como `12.3` = 12.3 %; múltiplos como número (`20` = 20x); fechas ISO `AAAA-MM-DD`.

**Categorías** (ledger por campo): `reported` (dato declarado en 10-K/10-Q/8-K) · `company_guidance` (guía de la empresa) · `consensus` (promedio de analistas, con fuente y fecha) · `own_estimate` (estimación propia) · `derived` (cálculo a partir de los anteriores).

## Bloques y campos

| Ruta | Contenido | Unidad | Categoría | De dónde se obtiene |
|---|---|---|---|---|
| `meta.ticker`, `company`, `sector`, `cik` | identificación | texto | reported | 10-K portada; SEC EDGAR |
| `meta.cutoff`, `report_date`, `report_display` | fecha de corte (ISO) y texto `Mes DD, YYYY` | fecha | derived | parámetro `CORTE` |
| `meta.modo` | `comprar` / `mantener` / `actualizar` | texto | — | decisión del usuario |
| `meta.quote_ts`, `quote_note` | marca de tiempo del precio | texto | reported | Yahoo Chart `regularMarketTime` |
| `market.price` | último cierre completo | US$ | reported | Yahoo Chart `{TK}_chart.json` |
| `market.shares_m`, `shares_note` | acciones en circulación y fecha | millones | reported | portada del 10-K |
| `market.market_cap_m`, `ev_m`, `net_cash_m` | capitalización = precio × acciones; EV = capitalización − caja neta | US$ m | derived | cálculo |
| `market.beta_2y`, `beta_qqq`, `corr.*`, `n_obs` | beta y correlación de retornos diarios (~504 días) | número | derived | `gbm_model.beta_corr` |
| `market.avg_vol_3m_m` | volumen promedio 63 sesiones | millones de acciones | derived | Yahoo Chart |
| `market.returns_pct` | 1M, 3M, 6M, 1A, 3A, 5A | % | derived | `gbm_model.returns` |
| `market.hi52`, `lo52`, `dd_episodes` | rango 52 sem.; caídas ≥ 15 % `(fecha pico, pico, fecha valle, valle, %)` | US$, % | derived | `gbm_model.drawdown_episodes` |
| `market.consensus` | n analistas, objetivo promedio/mediana/mín/máx, distribución de ratings, estimados FY+1/FY+2, últimas revisiones, fuente | US$, conteo | consensus | páginas de consenso (StockAnalysis/S&P) con fecha de descarga |
| `market.po`, `po_eps`, `po_mult`, `po_potential_pct` | precio objetivo 12 m = UPA × múltiplo del caso base; potencial = PO/precio − 1 | US$, x, % | own_estimate / derived | escenario Base |
| `technical.*` | SMA50/200, RSI14 (Wilder), pendiente SMA200, distancia a SMA, rango 52 sem., series para gráficas (`series.dates/price/sma50/sma200/rsi14`) | US$, % | derived | `gbm_model.tech_block` |
| `financials.FY.<FYxxxx>` | `rev, gp, oi, ni, eps, cfo, capex, da, sbc, bb (recompras), div, dil (acciones diluidas)`; `fcf = cfo − capex` y `ebitda = oi + da` se calculan | US$ m (eps US$; dil millones) | reported (fcf/ebitda derived) | 10-K, estados financieros; contraste con SEC companyfacts |
| `financials.Q.<QnFYxx>` | `rev, oi, ni, eps` por trimestre; cuatro por ejercicio transcrito | US$ m | reported | 8-K EX-99.1 / 10-Q |
| `financials.CAT` | `{segmento: [actual, previo]}`; suma = ventas | US$ m | reported | nota de segmentos del 10-K |
| `financials.GEO` | `{región: [actual, previo]}`; suma = ventas | US$ m | reported | nota geográfica del 10-K |
| `financials.BS` | `cash, ms_cur, ms_nc, debt_cur, debt_nc, ta, tl, equity, equity_prev, shares_out`; se derivan `debt`, `cash_total`, `net_cash` | US$ m | reported / derived | balance del 10-K |
| `financials.TTM` | último ejercicio (o UDM si hay trimestres nuevos) | US$ m | reported | igual que FY |
| `financials.tax_rate` | tasa efectiva = impuesto / utilidad antes de impuestos | % | derived | 10-K, nota de impuestos |
| `financials.pe`, `ev_ebitda`, `fcf_yield_pct`, `roic_gross`, `debt_ebitda`, `peg`, `eps_growth`, `rev_growth`, `nopat` | múltiplos y calidad | x, % | derived | cálculo |
| `financials.new_debt` | deuda nueva posterior al cierre | US$ m | reported | 8-K (emisión) |
| `history.pe_self`, `pe_peers`, `cal_days`, `pe_median` | P/U de la empresa y los pares **en las mismas fechas** (precio / UPA del último 10-K ya presentado; `null` si UPA ≤ 0 o P/U > 150) | x | derived | `gbm_model.pe_series` (Yahoo + SEC companyfacts) |
| `scenarios.items[]` | `name, prob, rev, om_pct, oi, ni, eps, shares, tax_pct, other, multiple, price, ret_pct, assumption`; precio = UPA × múltiplo; **probabilidades suman 100** | US$ m, %, x | own_estimate | `gbm_model.scen` |
| `scenarios.expected_price`, `expected_return_pct` | promedio ponderado por probabilidad | US$, % | derived | `gbm_model.expected` |
| `entry.zones` | `ahora`, `A`, `B`, `C`: `price, base_ret, exp_ret, bear_ret, bull_ret, pe_ttm, pe_fy1, fcf_yield, vs_now` | US$, % | derived | `gbm_model.entry_zone` |
| `entry.max_pct`, `tranches_pct`, `tranches_usd`, `max_usd` | posición máxima (% de la cuenta), reparto por tramo (suma = máximo) y dólares = % × cuenta tras depósitos | %, US$ | own_estimate / derived | decisión del analista + cuenta del usuario |
| `score.items[]`, `score.total` | `(criterio, evidencia, puntos, máximo)`; total sobre 100; no es probabilidad | puntos | derived | `gbm_model.conviction_score` |
| `portfolio` | `weights`, `stocks`, `limit` (7), `acct` (`total, cash, deposit, deposit_date, after_deposit`), `snapshot` | %, US$ | reported (dato del usuario) | captura de la cartera del usuario; si no hay: `weights = {}` y se escribe "sin dato" |

## Mapeo hacia `motor/build_template.py`

El esqueleto trae un `EJEMPLO` plano mínimo. Al cargar este JSON, los campos equivalen así: `price = market.price`, `shares_m = market.shares_m`, `po/po_eps/po_mult = market.*`, `segments = [(k, v[0]) for k, v in financials.CAT.items()]`, `growth = [(k, (v[0]/v[1]-1)*100) ...]`, `scenarios = scenarios.items`, `ratings = market.consensus.ratings`, `zones = [(letra, entry.zones[letra].price, color)]`, `score = [(criterio, evidencia, puntos, máx)]`. Los colores (`G.BLUE`, `G.SAGE`, `G.TURQ`) los pone el build, no el JSON.

## Aserciones que ejecuta el modelo (fallan con mensaje, no se ocultan)

Suma de segmentos = ventas (año actual y previo) · suma de geografías = ventas · trimestres = ejercicio (ventas, utilidad operativa, utilidad neta; UPA con tolerancia 0.06) · utilidad neta / acciones diluidas ≈ UPA · activos = pasivos + patrimonio · capitalización = precio × acciones · recomendaciones suman n analistas · probabilidades = 100 · PO = UPA × múltiplo · bajista < base < alcista · zonas A > B > C · tramos suman el máximo · dólares = % × cuenta · pesos de cartera ≈ 100 · último cierre = fecha de corte.
