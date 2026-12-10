# -*- coding: utf-8 -*-
"""Genera el reporte MELI gbm (9 paginas carta) desde data/meli_input.json. Reutiliza los helpers SVG/CSS de ../nvda_2026-12-09/build_nvda.py.
Ejecutar: python model_meli.py && python build_meli.py ; PDF con Chrome headless (--print-to-pdf)."""
import base64, html, json, math, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / 'data' / 'meli_input.json', encoding='utf-8'))
OUT = HERE / 'render'; OUT.mkdir(exist_ok=True)
FONT = base64.b64encode((HERE.parent / 'data' / 'plex-400.woff2').read_bytes()).decode()
M, FN, H, SCN, SCORE, PORT, TECH, META = D['market'], D['financials'], D['history'], D['scenarios'], D['score'], D['portfolio'], D['technical'], D['meta']
CONS = M['consensus']; P = M['price']; items = SCN['items']
TEAL, BLUE, TURQ, CORAL, RED, NAVY, SAGE, LAV, GREY, PALE = '#006A7C', '#3E5DA8', '#2AB09E', '#E07C44', '#A43A43', '#1A2740', '#6F927D', '#B5B9DF', '#E3E3E3', '#F4F6F8'
_src = open(HERE.parent / 'nvda_2026-12-09' / 'build_nvda.py', encoding='utf-8').read()
def _seg(a, b): i = _src.index(a); return _src[i:_src.index(b, i)]
exec(_seg('def e(x):', '# ------------------------------------------------------------------ numeros base'), globals())
exec(_seg('# ------------------------------------------------------------------ SVG', '# ================================================================== PAGINA 1').replace("txt(8, py - 2.5, f'Precio hoy", "txt(8, 8, f'Línea punteada = precio hoy"), globals())
_css_src = _src[_src.index("css = f'''@font-face"):_src.index('pages = [')]
exec(_css_src, globals())
potential = M['po_potential_pct']; T, FY, M9 = FN['TTM'], FN['FY'], FN['M9']; QS = FN['QS']; BAL = FN['BAL']; SH = M['shares_m']

# ---------------------------------------------------------------- comprobaciones
assert abs(M['market_cap_m'] - P * SH) < 2
assert abs(M['po'] - M['po_eps'] * M['po_mult']) < M['po_mult'] * .006 + 1
assert sum(s['prob'] for s in items) == 100
assert abs(sum(s['prob'] * s['price'] for s in items) / 100 - SCN['expected_price']) < .06
assert sum(g[1] for g in FN['GEO']) == 10750
cred = FN['CREDIT']; gross = sum(v[0] for v in cred.values()); allow = sum(v[1] for v in cred.values()); assert gross == 17884 and allow == 4844
debt_rows = [('Deuda colateralizada (titulizaciones)', 4164), ('Bills financieros y CDB (Brasil)', 3119), ('Préstamos bancarios', 2361), ('Notas senior 2031/2033/2036', 2253), ('Notas comerciales', 586), ('Pagarés', 325), ('Líneas garantizadas', 233), ('Arrendamientos financieros', 116), ('Otras líneas', 33)]
assert sum(v for _, v in debt_rows) == BAL['loans_payable_cur'] + BAL['loans_payable_nc'] == 13190
sc_base = items[1]


def rev_oi_chart(cats, rev, oi, om, w=270, h=150):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 22, h - 22, 8, w - 8; ymax = max(rev) * 1.1; n = len(cats); step = (right - left) / n; bw = step * .34
    Y = lambda v: bot - v / ymax * (bot - top)
    for i, c in enumerate(cats):
        cx = left + step * i + step / 2
        s += f'<rect x="{cx-bw-1:.1f}" y="{Y(rev[i]):.1f}" width="{bw:.1f}" height="{bot-Y(rev[i]):.1f}" fill="{BLUE}"/>' + txt(cx - bw / 2 - 1, Y(rev[i]) - 3, f'{rev[i]/1000:,.1f}', 5.8, 700, '#111', 'middle')
        s += f'<rect x="{cx+1:.1f}" y="{Y(oi[i]):.1f}" width="{bw:.1f}" height="{bot-Y(oi[i]):.1f}" fill="{TURQ}"/>' + txt(cx + bw / 2 + 1, Y(oi[i]) - 3, f'{oi[i]/1000:,.1f}', 5.8, 700, TEAL, 'middle')
        s += f'<rect x="{cx-12:.1f}" y="3" width="24" height="11" rx="2.5" fill="{GREY}"/>' + txt(cx, 11.2, f'{om[i]:.1f}%', 6, 400, '#111', 'middle') + txt(cx, bot + 9, c, 6, 400, '#444', 'middle')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

# ================================================================== PAGINA 1
cap_bn = M['market_cap_m'] / 1000
geo = [(n, v) for n, v in FN['GEO']]
credit_seg = [(n, v[0]) for n, v in cred.items()]
pe_ttm, pe26, pe27c, pe27o = FN['pe_ttm'], FN['pe_fy26e'], FN['pe_fy27_cons'], FN['pe_fy27_own']
pev = M['price_events']
p1 = f'''<div class="kpis"><span><b>PO 12m (base propio):</b> {usd(M['po'])}</span><span><b>Potencial:</b> {pc(potential, 1, True)}</span><span><b>Capitalización:</b> US${cap_bn:.1f} mil M</span><span><b>Precio:</b> {usd(P, 2)} (intradía 12-09)</span></div>
<div class="twocol p1cols"><div class="left"><p class="hero">Líder de comercio electrónico y fintech en América Latina: crece 45% al año y gana menos que hace un año (nueve meses −7%) porque reinvierte el margen en envíos gratis, logística y crédito; la acción ya no es cara frente a su historia, pero tampoco ofrece margen de seguridad hasta que el margen operativo se estabilice.</p>
<h2>¿Quién es MercadoLibre?</h2><p>Opera el mercado en línea más grande de la región (Brasil, México, Argentina y otros países), su red logística propia y Mercado Pago, que ofrece cuenta digital, adquirencia, inversiones y crédito. Ejemplo concreto: un comprador en São Paulo paga con la tarjeta de crédito de Mercado Pago un artículo vendido por un comercio que usa Mercado Envíos; MercadoLibre cobra comisión por la venta, envío, publicidad, procesamiento del pago e intereses del crédito, es decir, gana varias veces con el mismo cliente.</p>
<p>Resultados del tercer trimestre de 2026 (8-K del 2026-11-04 y 10-Q del 2026-11-05): ingresos US$10,750 millones (+45% a/a; +41% sin efecto cambiario), utilidad operativa US$676 millones (margen 6.3%, −6% a/a), utilidad neta US$448 millones (+6%) y UPA US$8.83. La utilidad neta de nueve meses (US$1,331 millones) <b>es 7.4% menor</b> que la de 2025. La acción cayó 12.0% el día siguiente (de US$1,739.88 a US$1,530.28).</p>
{donut(geo, '10.75', 'US$ mil M · T3 2026')}<p class="note">Ingresos por país, T3 2026 (10-Q, nota de segmentos). Brasil +50% en USD (+41% sin efecto cambiario), México +47% (+36%), Argentina +26% (+42%).</p>
<h2>Cartera de crédito</h2><p>La cartera bruta es de US$17.9 mil M (+62% a/a según la empresa), con reservas de US$4.8 mil M (27.1% de la cartera). Las tarjetas son 47% del total; la mora de 15 a 90 días se mantiene en 7.0%, estable y cerca de mínimos históricos según la empresa. Es parcialmente un banco: las provisiones de nueve meses (US$3,862 millones) son 13.0% de los ingresos.</p>
{donut(credit_seg, '17.9', 'US$ mil M · cartera bruta', colors=[BLUE, TURQ, CORAL, NAVY])}<p class="note">Cartera de préstamos por tipo al 2026-09-30 (10-Q, nota 4), bruta antes de reservas.</p></div>
<aside class="panel"><h2 class="teal">Tesis de inversión</h2><ol>
<li><b>Crecimiento con share ganado.</b> Ingresos UDM US${T['rev']/1000:.1f} mil M; GMV +38% y TPV +53% en el T3; la empresa reporta ganancia de participación en Brasil, México y Argentina y usuarios fintech de 93 millones (+29%).</li>
<li><b>El margen se está pagando.</b> Margen operativo de 12.9% (T1 2025) a 6.3% (T3 2026): envío gratis, capacidad logística, marketing y provisiones por crédito crecen más rápido que las ventas. La administración dice que es una inversión; la tesis exige que revierta.</li>
<li><b>Precio razonable, no barato.</b> P/U UDM {pe_ttm}x, {pe26}x sobre UPA 2026e de consenso y {pe27c}x sobre 2027e de consenso ({pe27o}x sobre mi UPA base). El consenso supone ~{M['implied_mult_cons']:.0f}x la UPA 2027e para llegar a su objetivo de US$2,130.</li></ol>
<h2 class="teal">Valuación</h2><p>PO 12m base = UPA 2027e US${M['po_eps']:.2f} × {M['po_mult']}x = <b>{usd(M['po'])}</b> ({pc(potential, 1, True)}). Retorno esperado ponderado {pc(SCN['expected_return_pct'], 1, True)} con probabilidades de juicio propio (30/50/20), no calibradas. El objetivo promedio de 25 analistas es US$2,130 ({pc(M['upside_cons_pct'], 1, True)}), pero varias firmas lo recortaron tras el T3.</p>
<h2 class="teal">Cinco riesgos</h2><ul>
<li><b>Margen:</b> sigue cayendo si el envío gratis y la capacidad logística no se diluyen con volumen.</li>
<li><b>Crédito:</b> cartera +62% con tarjeta creciendo; un deterioro de mora golpea provisiones y utilidad.</li>
<li><b>Competencia:</b> Amazon y Shopee en Brasil, además de crédito de bancos digitales; la empresa describe la competencia como intensa pero estable.</li>
<li><b>Macro y tipo de cambio:</b> Brasil, México y Argentina; el efecto cambiario sumó 4 puntos al crecimiento del T3.</li>
<li><b>Fiscal y legal:</b> reclamos fiscales en Brasil; pérdidas razonablemente posibles de hasta US$768 millones sin provisión.</li></ul>
<div class="verdict"><b>Acción sugerida: MANTENER</b>; no agregar a este precio ni recortar. Primer tramo de compra del plan vigente en US$1,320.57 (página 8).</div>
<h2 class="teal">Qué rompería la tesis (salida)</h2><ul>
<li><b>Desaceleración:</b> GMV o TPV por debajo de 20% sin efecto cambiario, o ingresos que dejen de crecer por encima de 25%.</li>
<li><b>Manipulación contable futura:</b> reexpresión, cambio de criterio de provisiones sin explicación u opinión no limpia del auditor.</li>
<li><b>Inestabilidad con la dirección:</b> salida del CEO (Ariel Szarfsztejn) o de Marcos Galperin como presidente ejecutivo sin plan de sucesión claro.</li>
<li><b>Crédito (agregado):</b> mora de 15–90 días por encima de 8% o provisiones creciendo persistentemente más que la cartera.</li></ul>
<h2 class="teal">Cronología reciente</h2>{tbl(['Fecha', 'Hecho', 'Cierre'], [
['2026-11-04', 'Resultados T3 2026 (8-K tras el cierre)', usd(pev['2026-11-04'], 2)], ['2026-11-05', 'Primera sesión con resultados (−12.0%)', usd(pev['2026-11-05'], 2)],
['2026-11-19', 'BofA recorta objetivo de 2,400 a 2,000 (mínimo de cierre: US$1,355.00 el 11-20)', usd(pev['2026-11-19'], 2)], ['2026-11-27', 'Citi baja objetivo de 2,050 a 1,900', usd(pev['2026-11-27'], 2)],
['2026-12-04', 'Corte del portafolio usado en esta nota', usd(pev['2026-12-04'], 2)], ['2026-12-08', 'Último cierre completo', usd(pev['2026-12-08'], 2)]])}</aside></div>'''

# ================================================================== PAGINA 2
cats = ['FY22', 'FY23', 'FY24', 'FY25', 'UDM T3']
rev_s = [FY[y]['rev'] for y in ['2022', '2023', '2024', '2025']] + [T['rev']]
oi_s = [FY[y]['oi'] for y in ['2022', '2023', '2024', '2025']] + [T['oi']]
om_s = [o / r * 100 for o, r in zip(oi_s, rev_s)]
prov_pct = [FY[y]['prov'] / FY[y]['rev'] * 100 for y in ['2022', '2023', '2024', '2025']] + [M9['2026']['prov'] / M9['2026']['rev'] * 100]
cov_rows = [[n, n0(v[0]), n0(v[1]), f'{v[1]/v[0]*100:.1f}%', f'{v[0]/gross*100:.1f}%'] for n, v in cred.items()] + [['<b>Total</b>', f'<b>{n0(gross)}</b>', f'<b>{n0(allow)}</b>', f'<b>{allow/gross*100:.1f}%</b>', '<b>100.0%</b>']]
growth_rows = [('GMV Brasil (sin FX)', 36), ('GMV México (sin FX)', 21), ('GMV Argentina (sin FX)', 40), ('Ingresos Brasil (sin FX)', 41), ('Ingresos México (sin FX)', 36), ('Ingresos Argentina (sin FX)', 42), ('TPV total (sin FX)', 51), ('Publicidad (sin FX)', 51)]
p2 = f'''<div class="twocol"><div><h2>Ventajas competitivas</h2>{ul([
'<b>Ecosistema que se refuerza:</b> quienes compran y usan la cuenta generan 70% más GMV que quienes solo compran, 90% más TPV que quienes solo usan fintech y 3–4 veces más ingreso por usuario (carta del T3 2026).',
'<b>Logística propia:</b> 13 centros de distribución Metro abiertos en 12 meses; costo por envío en Brasil −5% a/a y −14% frente al T1 2025; robótica con ganancia de productividad de 70% en picking.',
'<b>Datos para prestar:</b> el marketplace aporta historial para originar crédito; costo de servir a un usuario fintech de ~US$1 al mes, estable desde el T1 2025.',
'<b>Publicidad y medios de comercio:</b> ingresos publicitarios +51% sin efecto cambiario; asesor de IA gestiona campañas de 56 mil vendedores.'])}</div>
<div><h2>Dónde crece (sustituto de participación de mercado)</h2><p class="note">No hay una serie primaria de cuota de mercado verificable en filings; la empresa solo afirma que ganó participación en sus tres mayores mercados. Se muestra el crecimiento a/a reportado sin efecto cambiario, T3 2026.</p>{hbars(growth_rows, unit='%', color=BLUE, h=122, label_w=118, maxv=60)}</div></div>
<div class="full"><h2>Barreras de entrada</h2>{ul([
'<b>Red de dos lados:</b> más compradores atraen vendedores y viceversa; los usuarios ecosistémicos (compran y usan Mercado Pago) crecen 33% y son los más valiosos.',
'<b>Capital intensivo, no replicable rápido:</b> inversión de US$1.2 mil M en capex en nueve meses (+35%) y red de 13 centros nuevos; un competidor debe financiar pérdidas de envío durante años (Shopee y Amazon lo hacen en Brasil).',
'<b>Licencias y regulación:</b> licencia de institución de pago y crédito en Brasil y México; ventaja de escala en crédito frente a fintechs, pero también obligaciones de capital y reportes regulatorios.',
'<b>Barrera frágil en el margen:</b> la competencia en Brasil obliga a mantener envío gratis desde R$19; la empresa lo describe como «intensa pero estable».'], '')}
<h2>Evolución de ventas, utilidad operativa y margen</h2><p>Las ventas se triplicaron en cuatro años (US$10.8 mil M en 2022 a US$38.5 mil M UDM), pero la utilidad operativa pasó de 9.9% de las ventas en 2022 a 7.4% UDM. El margen sufrió dos golpes: menor margen bruto (envío y financiamiento) y mayores provisiones por incobrables (de 6.9% de las ventas en 2023 a 13.0% en nueve meses de 2026).</p>
<div class="twocol"><div class="chartbox"><b>Ventas (azul) y utilidad operativa (verde) — US$ miles de millones</b>{rev_oi_chart(cats, rev_s, oi_s, om_s)}<small>Etiqueta gris = margen operativo. UDM al 2026-09-30 = FY2025 − 9M 2025 + 9M 2026. Fuente: 10-K, 10-Q y 8-K de SEC (companyfacts).</small></div>
<div class="chartbox"><b>Provisiones por incobrables como % de las ventas</b>{spark_bars(prov_pct, ['FY22', 'FY23', 'FY24', 'FY25', '9M 26'], color=CORAL, h=150, div=1, dec=1, unit='%')}<small>Provisión del estado de resultados ÷ ingresos y gastos financieros. 9M 2026 = 3,862 / 29,764.</small></div></div>
<h2>Calidad del crédito por producto (US$ m, 2026-09-30)</h2>{tbl(['Producto', 'Cartera bruta', 'Reserva', 'Reserva / cartera', '% de la cartera'], cov_rows)}
<p class="note">Fuente: 10-Q T3 2026, nota 4. Además, hay US$14.9 mil M de líneas de tarjeta no utilizadas (exposición fuera de balance, frente a US$9.0 mil M al cierre de 2025). Mora de 15–90 días: 7.0% (estable a/a y t/t); NIMAL 20.1% (−1 pp a/a por mezcla hacia tarjeta).</p></div>'''

# ================================================================== PAGINA 3
yrs = H['years']; xs = [f'FY{y[2:]}' if y != 'Hoy' else 'Hoy' for y in yrs]
series = [('MELI', H['pe_meli'], BLUE, 1.9), ('AMZN', H['pe_peers']['AMZN'], CORAL, 1.1), ('SE', H['pe_peers']['SE'], TURQ, 1.1), ('NU', H['pe_peers']['NU'], SAGE, 1.1)]
mult_grid = [20, 24, 28, 32, 36, 40]
eps_cols = [('FY2026e propio', FN['FY26E']['eps']), ('FY2027e base propio', M['po_eps']), ('FY2027e consenso', CONS['fy27_eps'])]
rows = []
for m in mult_grid:
    r = [f'<b>{m}x</b>']
    for nm, v in eps_cols:
        base = (m == M['po_mult'] and abs(v - M['po_eps']) < 1e-9); r.append(f'<span class="{"hl" if base else ""}">{usd(v * m)}</span>')
    rows.append(r)
pn = H['peers_now']
comp_rows = [['MELI (UDM GAAP)', f'{pe_ttm}x', f'{pe26}x', f'{pe27c}x'], ['Amazon (AMZN)', f"{pn['AMZN']['pe']}x (FY{pn['AMZN']['fy']})", 'sin dato', 'sin dato'], ['Sea Ltd (SE)', f"{pn['SE']['pe']}x (FY{pn['SE']['fy']})", 'sin dato', 'sin dato'], ['Nu Holdings (NU)', f"{pn['NU']['pe']}x (FY{pn['NU']['fy']})", 'sin dato', 'sin dato']]
req = lambda m, r: P * (1 + r) / m
inv_rows = [[f'{m}x', f'{P/m:.2f}', f'{req(m,.15):.2f}', f'{req(m,.30):.2f}', 'cubre' if req(m, .15) <= items[0]['eps'] else 'no cubre', 'cubre' if req(m, .15) <= M['po_eps'] else 'no cubre', 'cubre' if req(m, .15) <= CONS['fy27_eps'] else 'no cubre'] for m in (20, 24, 28, 32, 36, 40)]
pb = M['market_cap_m'] / BAL['equity']
med = H['pe_meli_median']
p3 = f'''<div class="callout"><b>Precio objetivo a 12 meses (caso base propio): {usd(M['po'])}.</b> UPA 2027e {usd(M['po_eps'], 2)} × múltiplo {M['po_mult']}x = {usd(M['po'])}; potencial {pc(potential, 1, True)} desde {usd(P, 2)}. Supone ventas +28% y margen operativo de 7%; no es una predicción, es la combinación que hace razonable el precio actual.</div>
<h2>¿Qué descuenta el mercado?</h2><p>A {usd(P, 2)} el mercado paga {pe_ttm}x la UPA UDM GAAP ({usd(T['eps'], 2)}), {pe26}x la UPA 2026e de consenso (US$36.67, menor que la de 2025) y {pe27c}x la UPA 2027e de consenso (US$52.63, +43.5%). Es el múltiplo UDM más bajo de la serie de cierres de ejercicio mostrada, pero ocurre con una UPA que cae, no que sube: <b>no es una ganga automática</b>. El objetivo promedio de US$2,130 equivale a ~{M['implied_mult_cons']:.0f}x la UPA 2027e de consenso: exige que el margen se recupere <i>y</i> que el mercado vuelva a pagar un múltiplo alto. Con mi base (UPA {usd(M['po_eps'], 2)}), el precio actual equivale a {pe27o}x.</p>
<div class="twocol p3cols"><div class="chartbox"><b>P/U histórico al cierre de cada ejercicio (x)</b>{multi_line(xs, series, 125)}<small>Precio al 31-dic ÷ UPA diluida GAAP del ejercicio; "Hoy" = precio actual ÷ UPA UDM (NU: último FY presentado). Valores &gt;125x fuera de escala (MELI FY21 807x); 2018–2020 sin UPA positiva. Mediana MELI FY21–FY25: {med}x (distorsionada por FY21). Utilidades GAAP, incluyen partidas no recurrentes.</small></div>
<div><b class="tt">Comparables — P/U (x)</b>{tbl(['Empresa', 'GAAP (último dato)', 'Año actual', 'Año +1'], comp_rows)}<p class="note">Pares: UPA GAAP diluida del último ejercicio presentado (SEC companyfacts) y precio Yahoo Chart del 2026-12-09. Estimados forward de pares: sin dato primario verificable. MELI año actual = UPA 2026e y año +1 = UPA 2027e, ambas de consenso S&amp;P Global. Los modelos de negocio no son idénticos: AMZN es comercio + nube; SE incluye juegos; NU es solo banco.</p></div></div>
<h2>Matriz de sensibilidad UPA × múltiplo (US$ por acción)</h2>{tbl(['Múltiplo / UPA'] + [f'{n}<br>{u:.2f}' for n, u in eps_cols], rows, 'sens')}
<p class="note">Caso base resaltado: {usd(M['po_eps'], 2)} × {M['po_mult']}x = {usd(M['po'])}. FY2026e propio = nueve meses reales + cuarto trimestre derivado del consenso de ingresos con margen de 6.5%; FY2027e consenso = US$52.63 (S&amp;P Global vía StockAnalysis, 2026-12-09). Ilustraciones aritméticas, no pronósticos ni valor intrínseco.</p>
<h2>Segundo método: valor en libros y retorno sobre capital</h2><p>Capitalización US${M['market_cap_m']/1000:,.1f} mil M ÷ patrimonio US${BAL['equity']/1000:.1f} mil M = <b>{pb:.1f}x valor en libros</b>; ROE UDM {FN['roe_ttm']}% (utilidad neta {n0(T['ni'])} ÷ patrimonio promedio). Rendimiento de utilidades {100/pe_ttm:.1f}% (1 ÷ P/U). Un ROE de 26% justifica un múltiplo alto sólo si se mantiene mientras el capital crece; con ROIC de {FN['roic']}% (capital invertido incluye el fondeo del crédito) el negocio todavía no supera con holgura su costo de capital (supuesto propio de 12%). El flujo libre no sirve como lente: el flujo operativo de US${n0(M9['2026']['cfo'])} millones (9M) incluye US$3.8 mil M de fondos de clientes y se consume en originar préstamos (US$6.2 mil M).</p>
<h2>Valuación inversa: ¿qué UPA 2027 necesita el precio actual?</h2>{tbl(['Múltiplo de salida', 'UPA para 0%', 'UPA para +15%', 'UPA para +30%', 'vs. bajista ' + f"{items[0]['eps']:.2f}", 'vs. base ' + f"{M['po_eps']:.2f}", 'vs. consenso ' + f"{CONS['fy27_eps']:.2f}"], inv_rows)}
<p class="note">UPA requerida = precio × (1 + retorno) ÷ múltiplo de salida. «Cubre» compara el +15% con el escenario correspondiente. Si el mercado paga 32x en diciembre de 2027, basta una UPA de {req(32,.15):.2f} (+{(req(32,.15)/FN['FY26E']['eps']-1)*100:.0f}% sobre 2026e) para ganar 15%.</p>'''

# ================================================================== PAGINA 4
cols = ['FY2023', 'FY2024', 'FY2025', 'UDM T3 26', 'FY2026e*', 'FY2027e**']
f26 = FN['FY26E']
rev_v = [FY['2023']['rev'], FY['2024']['rev'], FY['2025']['rev'], T['rev'], f26['rev'], sc_base['rev']]
oi_v = [FY['2023']['oi'], FY['2024']['oi'], FY['2025']['oi'], T['oi'], f26['oi'], sc_base['oi']]
ni_v = [FY['2023']['ni'], FY['2024']['ni'], FY['2025']['ni'], T['ni'], f26['ni'], sc_base['ni']]
da_v = [FY['2023']['da'], FY['2024']['da'], FY['2025']['da'], T['da'], None, None]
ebitda_v = [None if d is None else o + d for o, d in zip(oi_v, da_v)]
eps_v = [FY['2023']['eps'], FY['2024']['eps'], FY['2025']['eps'], T['eps'], f26['eps'], sc_base['eps']]
cfo_v = [FY['2023']['cfo'], FY['2024']['cfo'], FY['2025']['cfo'], T['cfo'], None, None]
gr = [FY['2023']['rev'] / FY['2022']['rev'] * 100 - 100, FY['2024']['rev'] / FY['2023']['rev'] * 100 - 100, FY['2025']['rev'] / FY['2024']['rev'] * 100 - 100, T['rev'] / FY['2025']['rev'] * 100 - 100, f26['rev'] / FY['2025']['rev'] * 100 - 100, sc_base['rev'] / f26['rev'] * 100 - 100]
def row(label, vals, f=lambda v: f'{v:,.0f}'): return [label] + [('n/d' if v is None else f(v)) for v in vals]
est_rows = [row('Ingresos y gastos financieros', rev_v), row('Variación (%)', gr, lambda v: f'{v:+.1f}%'), row('Utilidad operativa', oi_v), row('Margen operativo', [o / r * 100 for o, r in zip(oi_v, rev_v)], lambda v: f'{v:.1f}%'),
            row('EBITDA (UO + D&A)', ebitda_v), row('Utilidad neta', ni_v), row('Margen neto', [n / r * 100 for n, r in zip(ni_v, rev_v)], lambda v: f'{v:.1f}%'), row('UPA GAAP diluida (US$)', eps_v, lambda v: f'{v:.2f}'), row('Flujo operativo (incl. fondos de clientes)', cfo_v)]
bridge = [['Flujo operativo (CFO)', n0(M9['2025']['cfo']), n0(M9['2026']['cfo'])], ['Ajustes (intereses, activos digitales)', '70', '38'], ['Aumento de efectivo restringido por fondos de clientes', '−2,528', '−3,574'], ['Inversión en propiedad, equipo e intangibles', '−900', '−1,215'],
          ['Variación neta de cartera de préstamos', '−4,586', '−6,212'], ['Deuda neta de fintech (financiamiento del crédito)', '1,755', '2,719'], ['<b>Flujo libre ajustado (definición de la empresa)</b>', '<b>718</b>', '<b>443</b>']]
assert 6907 + 70 - 2528 - 900 - 4586 + 1755 == 718 and 8687 + 38 - 3574 - 1215 - 6212 + 2719 == 443
ret = M['returns_pct']
ins = json.load(open(HERE / 'data' / 'insiders.json', encoding='utf-8'))
buys = [x for x in ins if x['code'] == 'P']; sells = [x for x in ins if x['code'] == 'S']
assert len(buys) == 1 and not sells
b = buys[0]
p4 = f'''<div class="twocol p4cols"><div><h2>Información de la acción</h2>{tbl(['Dato', 'Valor'], [['Precio (intradía 12-09)', usd(P, 2)], ['Acciones (m, 2026-09-30)', f'{SH:,.3f}'], ['Capitalización (US$ m)', n0(M['market_cap_m'])], ['Deuda neta, def. empresa (US$ m)', n0(BAL['net_debt_co'])], ['Valor empresa (US$ m)', n0(M['ev_m'])],
['Beta 2 años vs SPY', f"{M['beta_2y']:.2f}"], ['Volumen prom. 3M (m)', f"{M['avg_vol_3m_m']:.2f}"], ['Rango 52 sem. (cierres)', f"{usd(TECH['lo52'], 2)} – {usd(TECH['hi52'], 2)}"], ['Caída desde máximo 52s', f"{TECH['drawdown_from_hi_pct']:.1f}%"], ['Máximo histórico de cierre', f"{usd(M['ath'], 2)} ({M['ath_date']})"]])}
{tbl(['Rend. 1M', '3M', '6M', '1A', '3A', '5A'], [[pc(ret[k], 1, True) for k in ['1M', '3M', '6M', '1A', '3A', '5A']]])}<p class="note">Retornos al cierre del 2026-12-08 (Yahoo Chart). Máx. retroceso de 10 años: {M['ten_year_max_dd_pct']}% (cierre del {M['ten_year_max_dd_date']}); el actual contra el máximo histórico es {(P/M['ath']-1)*100:.1f}%.</p>
<h2>Múltiplos y estimados</h2>{tbl(['Métrica', 'Valor', 'Base'], [['P/U UDM GAAP', f'{pe_ttm}x', f"UPA {usd(T['eps'], 2)}"], ['P/U 2026e consenso', f'{pe26}x', 'UPA 36.67'], ['P/U 2027e consenso', f'{pe27c}x', 'UPA 52.63'], ['P/U 2027e base propio', f'{pe27o}x', f"UPA {usd(M['po_eps'], 2)}"], ['EV/EBITDA UDM', f"{FN['ev_ebitda']}x", f"EBITDA {n0(T['ebitda'])}"], ['Precio / valor en libros', f'{pb:.1f}x', f"Patrimonio {n0(BAL['equity'])}"], ['Deuda neta / EBITDA', f"{FN['nd_ebitda']:.2f}x", 'incluye fondeo del crédito'], ['ROE UDM', f"{FN['roe_ttm']}%", 'patrimonio promedio'], ['ROIC UDM (NOPAT 25.5%)', f"{FN['roic']}%", 'capital = deuda neta + patrimonio']])}
<h2>Estimados financieros (US$ m)</h2>{tbl(['Renglón'] + cols, est_rows)}<p class="note">*FY2026e = 9M reales + T4 derivado del consenso de ingresos (US${n0(CONS['fy26_rev'])} − 29,764) con margen operativo de 6.5% y razón utilidad neta/operativa de 9M. **FY2027e = caso base propio (ventas +28%, margen 7%). UDM = FY2025 − 9M 2025 + 9M 2026. D&amp;A de 2023 y de proyecciones: n/d. Consenso (S&amp;P Global): ventas 2026 41,820 / 2027 53,730; UPA 36.67 / 52.63.</p>
<h2>Del flujo operativo al flujo libre ajustado, 9M (US$ m)</h2>{tbl(['Concepto', '9M 2025', '9M 2026'], bridge)}<p class="note">Definición de la empresa (comunicado 2026-11-04). El flujo operativo de MELI incluye aumentos en fondos de clientes por pagar (US$3.8 mil M en 9M 2026) y no es comparable con el de una empresa no financiera.</p></div>
<div><h2>Series accionarias y derechos</h2>{tbl(['Clase', 'Voto', 'Observación'], [['Acciones ordinarias (única)', '1 voto por acción', 'Proxy 2026-04-23; 50,697,182 acciones al 2026-04-14'], ['Recompra', '—', 'sin programa; recompra de US$1 m en 9M (ajustes de impuestos)'], ['Dividendo', '—', 'no paga']])}
<h2>Principales accionistas</h2>{tbl(['Titular', 'Acciones', '%', 'Fecha dato'], [['Baillie Gifford &amp; Co.', '3,233,259', '6.4%', '13G/A 2026-05-06 (7.46% en proxy)'], ['Galperin Trust (Marcos Galperin)', 'n/d', '6.7%', '13D/A 2026-06-17 (7.00% en proxy)'], ['Capital Research Global Investors', '2,717,172', '5.4%', '13G 2026-05-14'], ['Directores y funcionarios (17)', '129,974', '&lt;1%', 'Proxy, 2026-04-14']])}<p class="note">Los porcentajes son los que cada titular declaró en su formulario; no es una lista completa de tenedores ni tenencia actual. El fideicomiso de Galperin bajó de 7.00% a 6.7%; el 13D/A no se interpretó más allá de ese dato.</p>
<h2>Dilución y retorno de capital</h2><p>Acciones diluidas promedio: 50.697 m en 9M 2026 contra 50.697 m en 9M 2025 (sin cambio); T3: 50,697,106 contra 50,697,284. No hay emisión ni recompra relevante. La compensación de largo plazo (LTRP) se paga en efectivo y se acumula como gasto (US$235 m en 9M 2026, US$252 m en 9M 2025): no diluye, pero consume caja. En septiembre de 2026 emitió US$1.0 mil M de notas a 2036 (5.850%) para reforzar liquidez, no para recomprar acciones.</p>
<h2>Insiders (Forms 3/4/5, 2026-06-01 a 2026-12-09)</h2><p><b>Compras en mercado abierto: 1.</b> {b['owner']} compró {b['shares']:.2f} acciones el {b['date']} a US${b['price']:,.2f} (≈US${b['shares']*b['price']/1000:.0f} mil). <b>Ventas: 0.</b> Otras operaciones del período: otorgamientos anuales de acciones a directores (94 acciones cada uno, 2026-06-12) y una donación (250 acciones, 2026-06-10). La compra es pequeña frente al tamaño de la empresa y ocurrió antes del recorte de resultados; es una señal débil, no una validación.</p></div></div>'''

# ================================================================== PAGINA 5
raw = json.load(open(HERE / 'data' / 'MELI_chart.json'))['chart']['result'][0]
allp = [(dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat(), c) for t, c in zip(raw['timestamp'], raw['indicators']['quote'][0]['close']) if c is not None and dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat() <= '2026-12-08']
CL = dict(allp); yr = allp[-252:]; rdates = [d for d, _ in yr]; rpx = [c for _, c in yr]
r_ = CONS['ratings']
def ratings_svg(w=250, h=96):
    order = [('Compra fuerte', r_['strong_buy'], TEAL), ('Compra', r_['buy'], TURQ), ('Mantener', r_['hold'], LAV), ('Venta', r_['sell'], CORAL), ('Venta fuerte', r_['strong_sell'], RED)]
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; mx = max(v for _, v, _ in order); y = 4
    for nm, v, col in order:
        bw = 130 * v / mx; s += txt(0, y + 8, nm, 6.4) + f'<rect x="64" y="{y}" width="{max(bw, .8):.1f}" height="10" fill="{col}"/>' + txt(64 + bw + 3, y + 8, f'{v}', 6.6, 700); y += 17
    return s + '</svg>'
cons_rows = [['Ventas 2026 (US$ m)', n0(CONS['fy26_rev']), n0(f26['rev']), f"{(f26['rev']/CONS['fy26_rev']-1)*100:+.1f}%", 'T4 derivado del propio consenso: sin ventaja informativa'], ['UPA 2026 (US$)', f"{CONS['fy26_eps']:.2f}", f"{f26['eps']:.2f}", f"{(f26['eps']/CONS['fy26_eps']-1)*100:+.1f}%", '9M reales 26.25 + T4 estimado'],
             ['Ventas 2027 (US$ m)', n0(CONS['fy27_rev']), n0(sc_base['rev']), f"{(sc_base['rev']/CONS['fy27_rev']-1)*100:+.1f}%", 'Mi base usa +28% sobre mi 2026e'], ['UPA 2027 (US$)', f"{CONS['fy27_eps']:.2f}", f"{sc_base['eps']:.2f}", f"{(sc_base['eps']/CONS['fy27_eps']-1)*100:+.1f}%", 'Consenso supone margen ~7.5%; yo 7.0%'],
             ['Objetivo a 12 meses (US$)', f"{CONS['pt_mean']:,.0f}", f"{M['po']:,.0f}", f"{(M['po']/CONS['pt_mean']-1)*100:+.1f}%", 'Consenso necesita ~40x la UPA 2027e']]
rx = lambda a, b: (CL[b] / CL[a] - 1) * 100
react = [['Resultados T3 2026 (8-K tras el cierre)', '2026-11-04/05', usd(CL['2026-11-04'], 2), usd(CL['2026-11-05'], 2), f"{rx('2026-11-04','2026-11-05'):+.1f}%"], ['Recorte de BofA (2,400 → 2,000)', '2026-11-18/19', usd(CL['2026-11-18'], 2), usd(CL['2026-11-19'], 2), f"{rx('2026-11-18','2026-11-19'):+.1f}%"], ['Rebote posterior al mínimo', '2026-11-19/27', usd(CL['2026-11-19'], 2), usd(CL['2026-11-27'], 2), f"{rx('2026-11-19','2026-11-27'):+.1f}%"], ['Semana previa a esta nota', '2026-12-03/08', usd(CL['2026-12-03'], 2), usd(CL['2026-12-08'], 2), f"{rx('2026-12-03','2026-12-08'):+.1f}%"]]
fc = [[a, b_, c, d, e_] for a, b_, c, d, e_ in CONS['latest']]
p5 = f'''<h2>Consenso del mercado — 2026-12-09</h2><div class="twocol"><div><p><b>{CONS['n']} analistas</b> (S&amp;P Global Market Intelligence, vía StockAnalysis.com, consultado el 2026-12-09). Objetivo promedio <b>US${CONS['pt_mean']:,.0f}</b> ({pc(M['upside_cons_pct'], 1, True)} vs {usd(P, 2)}), mediana US${CONS['pt_median']:,.0f}, mínimo US${CONS['pt_low']:,.0f}, máximo US${CONS['pt_high']:,.0f}. Calificación consenso: Compra.</p>{tbl(['Firma', 'Calificación', 'Acción', 'Objetivo (US$)', 'Fecha'], fc)}</div><div class="chartbox"><b>Distribución por recomendación (n = {CONS['n']})</b>{ratings_svg()}<small>Jul-2026: 15 compra fuerte, 5 compra, 4 mantener (24 analistas); diciembre: 16/5/4 (25). Sin ventas. Las recomendaciones casi no cambiaron, pero los objetivos sí se recortaron.</small></div></div>
<div class="chartbox"><b>Precio de la acción y objetivos (US$) — últimos 12 meses, cierres diarios</b>{price_chart(rdates, rpx, lines=[('Consenso promedio US$' + f"{CONS['pt_mean']:,.0f}", CONS['pt_mean'], TEAL), ('PO propio base US$' + f"{M['po']:,.0f}", M['po'], CORAL), ('Primer tramo plan US$1,321', 1320.57, SAGE)], marks=[('2026-11-04', 'Resultados T3', RED), ('2026-11-20', 'Mín. 1,355', RED), ('2026-11-27', 'Citi baja', TEAL)], ymin=1200, ymax=2700, h=130)}<small>Fuente: Yahoo Chart (cierres, sin dividendos). Máximo histórico de cierre US$2,613.63 el 2025-06-30. Consenso y PO fechados 2026-12-09.</small></div>
<h2>Consenso frente a mi estimación</h2>{tbl(['Métrica', 'Consenso', 'Mi estimación', 'Diferencia', 'Lectura'], cons_rows)}
<h2>Reacción del precio a cada evento (cierres, US$)</h2>{tbl(['Evento', 'Fecha', 'Cierre previo', 'Cierre', 'Variación'], react)}<p class="note">Las causas atribuidas a movimientos de precio por la prensa no son verificables en filings. El mínimo de cierre (US$1,355.00) fue un día después del recorte de BofA; el 12-09 la firma volvió a mantener US$2,000 con calificación Compra.</p>
<div class="contact"><div><b>Vboveda Research</b><br>Elaborado con IA personal<br>Formato inspirado en GBM Research</div><div><b>Alcance</b><br>Análisis personal de MELI (posición existente), modo mantener / análisis completo. No es un reporte de GBM.</div><div><b>Corte</b><br>Datos hasta 2026-12-09 (precio intradía). Último reporte trimestral: T3 2026, 10-Q presentado el 2026-11-05.</div></div>
<h2>Declaraciones y límites</h2><div class="twocol"><p>Este documento resume el análisis de una sola persona asistida por IA a partir de filings de la SEC, comunicados de resultados y fuentes de mercado fechadas. Las cifras provienen del 8-K (EX-99.1) y del 10-Q del T3 2026. El precio objetivo y los escenarios son estimaciones propias con probabilidades de juicio; no están calibrados ni son una garantía. Los estimados propios de 2026 y 2027 son derivaciones simples, no un modelo completo.</p><p>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. El plan de acción es condicional y no se ha registrado ninguna operación. El análisis no sustituye revisar el siguiente reporte trimestral ni la liquidación de costos, comisiones, tipo de cambio e impuestos aplicables a un residente en México en GBM.</p></div>'''

# ================================================================== PAGINA 6
qk = ['Q3 25', 'Q4 25', 'Q1 26', 'Q2 26', 'Q3 26']
prev_year = {'Q3 25': 5312, 'Q4 25': 6059, 'Q1 26': 5935, 'Q2 26': 6790, 'Q3 26': 7409}
assert FY['2024']['rev'] - 14718 == 6059
lbl = {'Q3 25': 'T3 2025', 'Q4 25': 'T4 2025', 'Q1 26': 'T1 2026', 'Q2 26': 'T2 2026', 'Q3 26': 'T3 2026'}
epsq = {'Q3 25': 8.32, 'Q4 25': FN['EPS_Q']['Q4 25'], 'Q1 26': 8.23, 'Q2 26': FN['EPS_Q']['Q2 26'], 'Q3 26': 8.83}
qrows = [[lbl[k], n0(QS[k][0]), f"{(QS[k][0]/prev_year[k]-1)*100:+.1f}%", n0(QS[k][1]), f"{QS[k][1]/QS[k][0]*100:.1f}%", n0(QS[k][2]), f'{epsq[k]:.2f}', 'sin dato'] for k in qk]
q3 = [['Ingresos y gastos financieros', '10,750', '7,409', '+45.1%', 'Brasil +50%, México +47%, Argentina +26% en USD'], ['Costo de ingresos y gastos financieros', '6,366', '4,200', '+51.6%', 'Sube más que ventas: margen bruto 40.8% vs 43.3%'], ['Utilidad bruta', '4,384', '3,209', '+36.6%', 'Menor margen por envíos, financiamiento y mezcla'],
      ['Producto y tecnología', '745', '567', '+31.4%', 'Apalancamiento operativo: sube menos que ventas'], ['Ventas y marketing', '1,243', '833', '+49.2%', '11.6% de ingresos; más afiliados en Brasil'], ['Provisión por incobrables', '1,342', '815', '+64.7%', '12.5% de los ingresos (11.0% hace un año)'],
      ['Gastos generales', '378', '270', '+40.0%', 'Reclutamiento de la nueva capacidad logística'], ['Utilidad operativa', '676', '724', '−6.6%', 'Margen 6.3% (9.8% hace un año; 6.7% en T2)'], ['Utilidad neta', '448', '421', '+6.4%', 'Menor tasa de impuesto (25.5%) y menores pérdidas cambiarias (72 vs 102)']]
assert 4384 - (745 + 1243 + 1342 + 378) == 676 and 3209 - (567 + 833 + 815 + 270) == 724
qlist = ['Q1 25', 'Q2 25', 'Q3 25', 'Q4 25', 'Q1 26', 'Q2 26', 'Q3 26']; qlab = ['T1 25', 'T2 25', 'T3 25', 'T4 25', 'T1 26', 'T2 26', 'T3 26']
p6 = f'''<div class="twocol"><div><h2>Resumen del negocio</h2><p>Dos negocios en un ecosistema: <b>Comercio</b> (marketplace, envíos, publicidad, ventas propias) y <b>Fintech</b> (pagos, adquirencia, cuenta digital, inversiones, seguros y crédito). Por segmento geográfico, Brasil aporta 56% de los ingresos, México 23%, Argentina 17% y otros países 5%; Argentina genera la mayor contribución directa (US$613 m) y Brasil la menor relativa a su tamaño (US$479 m, 8.0% de sus ingresos).</p>
<p><b>Clasificación Lynch:</b> crecimiento rápido con componente cíclico (consumo y crédito en mercados emergentes). <b>Círculo de competencia:</b> parcial; entiendo el modelo de ecosistema y la economía del envío, pero no puedo modelar con precisión el crédito en Brasil y México a tres años. <b>Foso:</b> fuerte en escala y red; medio en margen.</p></div>
<div><h2>Salud financiera</h2><p>Bandera: <b>deteriorando en margen, estable en calidad de crédito reportada, sin dilución</b>. Margen operativo de 12.9% (T1 2025) a 6.3% (T3 2026). Patrimonio US$8.2 mil M frente a una cartera de US$17.9 mil M y activos de US$57.3 mil M: el apalancamiento es el normal de un banco, pero las provisiones (US$4.9 mil M) cubren 27% de la cartera. Liquidez propia: efectivo US$4.2 mil M e inversiones US$4.7 mil M; efectivo restringido de US$14.6 mil M respalda fondos de clientes (US$17.4 mil M por pagar).</p></div></div>
<h2>Últimos cinco trimestres — US$ m (UPA GAAP en US$)</h2>{tbl(['Trimestre', 'Ingresos', 'Crec. a/a', 'Util. operativa', 'Margen op.', 'Util. neta', 'UPA GAAP', 'vs. consenso'], qrows)}<p class="note">T4 2025 derivado (FY2025 − 9M 2025). UPA de T2 2026 = acumulado 6M 17.42 − T1 8.23. Crecimiento a/a del T4 2025 usa T4 2024 = FY2024 − 9M 2024. Consenso por trimestre: sin dato primario.</p>
<h2>Último trimestre, línea por línea (US$ m)</h2>{tbl(['Renglón', 'T3 2026', 'T3 2025', 'Var.', 'Qué significa'], q3)}<p class="note">Fuente: 8-K EX-99.1 del 2026-11-04. Los gastos operativos subieron US$1,223 m y la utilidad bruta US$1,175 m; de ahí la caída de US$48 m en utilidad operativa. 43% del aumento de gastos son provisiones.</p>
<div class="twocol"><div><h2>Deuda y calidad del balance</h2>{tbl(['Deuda (US$ m, 2026-09-30)', 'Importe'], [[a, n0(v)] for a, v in debt_rows] + [['<b>Total préstamos y otros pasivos financieros</b>', '<b>13,190</b>']])}{ul([
'<b>Deuda corporativa:</b> notas senior 2031 (3.125%), 2033 (4.900%) y 2036 (5.850%, emitida en sep-2026 por US$1.0 mil M): US$2.25 mil M; el resto financia la cartera de crédito (titulizaciones, CDB, bancos).',
'<b>Arrendamientos operativos:</b> US$2.96 mil M (nuevos centros logísticos).',
'<b>Deuda neta (def. empresa):</b> US$8.0 mil M (4.7 al cierre de 2025), incluye fondeo del crédito.',
'<b>Contingencias:</b> pérdidas razonablemente posibles de hasta US$768 m sin provisión (9.4% del patrimonio); disputas de retención de impuestos entre Brasil y Argentina con provisión a tasa de 15%.'])}</div>
<div><div class="chartbox"><b>Ingresos trimestrales — US$ mil M</b>{spark_bars([QS[k][0] for k in qlist], qlab, color=BLUE, h=92)}<small>Fuente: 10-Q y 8-K (SEC companyfacts).</small></div>
<div class="chartbox"><b>Margen operativo trimestral (%)</b>{spark_bars([QS[k][1] / QS[k][0] * 100 for k in qlist], qlab, color=CORAL, h=92, div=1, dec=1, unit='%')}<small>Utilidad operativa ÷ ingresos y gastos financieros. El T3 2026 es el nivel más bajo de la serie.</small></div></div></div>'''

# ================================================================== PAGINA 7
risks = [dict(name='Compresión de margen (envío gratis, logística, marketing)', p=4, i=4, sig='Margen operativo &lt; 5% o T4 2026 por debajo de 6%'),
         dict(name='Deterioro de crédito (cartera +62%, tarjetas 47%)', p=3, i=5, sig='Mora 15–90 d &gt; 8%; provisiones &gt; 14% de ingresos'),
         dict(name='Competencia en Brasil/México (Amazon, Shopee, bancos digitales)', p=3, i=4, sig='Pérdida de cuota; mayor subsidio de envío'),
         dict(name='Macro, tipo de cambio y Argentina', p=3, i=3, sig='Devaluación fuerte; recesión en Brasil'),
         dict(name='Fiscal, legal y regulatorio (Brasil)', p=2, i=3, sig='Fallo adverso en el caso de retención; nuevas reglas de crédito')]
for r in risks: r['score'] = r['p'] * r['i']
risk_rows = [[str(i + 1), r['name'], f"{r['p']}", f"{r['i']}", f"{r['score']}", r['sig']] for i, r in enumerate(risks)]
scen_rows = [[s['name'], f"{s['prob']}%", n0(s['rev']), f"{s['om_pct']:.1f}%", f"{s['eps']:.2f}", f"{s['multiple']}x", usd(s['price']), f"{s['ret_pct']:+.1f}%", s['assumption']] for s in items]
ep, er = SCN['expected_price'], SCN['expected_return_pct']
# scen_bars usa 'name','prob','price','ret_pct','eps','multiple'
p7 = f'''<div class="twocol"><div><h2>Vientos de cola y de frente</h2>{ul([
'<b>Cola (+):</b> penetración del comercio electrónico en América Latina en su ritmo más rápido desde 2020 (según la empresa); ventas de publicidad +51%; usuarios fintech 93 millones; asociación con Netflix para publicidad en televisión conectada desde 2027.',
'<b>Frente (−):</b> reforma fiscal y consumo débil en México (GMV +21% sin efecto cambiario, el menor de las tres economías); competencia por crédito (Amazon con NuPay, Shopee con fondos de crédito); precios de energía más altos que subieron costos de transporte.',
'<b>Macro:</b> tasas altas en EE.UU. y un dólar fuerte encarecen financiamiento en mercados emergentes; el efecto cambiario sumó cuatro puntos al crecimiento del T3, así que parte del +45% es prestado.'])}
<h2>Catalizadores 3–12 meses (máximo tres)</h2>{tbl(['Fecha', 'Evento', 'Signo'], [['~fines de feb-2027 (estimada; el reporte previo fue el 2026-02-24)', 'Resultados T4 2026: ¿el margen toca fondo? ¿la mora sigue en 7%?', '+ / −'], ['Temporada alta (nov–dic 2026)', 'Efecto de la capacidad logística nueva y de las promociones en margen del T4', '+ / −'], ['Sin fecha confirmada', 'Fallo de segunda instancia en el caso de retención de impuestos Brasil–Argentina', '−']])}
<h2>Mapa de riesgos</h2>{tbl(['#', 'Riesgo', 'P', 'I', 'P×I', 'Señal / umbral'], risk_rows)}</div>
<div><div class="chartbox"><b>Matriz probabilidad × impacto (1–5)</b>{risk_matrix(risks)}<small>Valoración cualitativa propia; los números corresponden a la tabla.</small></div>
<h2>Caso alcista vs. bajista</h2><p><b>Alcista:</b> el margen se recupera a 9% por apalancamiento operativo (cada envío cuesta menos), la mora sigue en 7% y el mercado vuelve a pagar 36x: UPA {items[2]['eps']:.2f} × 36 = {usd(items[2]['price'])}.</p><p><b>Bajista:</b> el margen queda en 5.5%, las provisiones siguen subiendo con la cartera y el múltiplo baja a 24x: UPA {items[0]['eps']:.2f} × 24 = {usd(items[0]['price'])}.</p>
<p><b>Pre-mortem:</b> «Estamos en 2028 y perdí 40%»: lo más probable es que el crédito (tarjeta) creció más rápido que la capacidad de cobro en una recesión de Brasil, con la competencia obligando a seguir subsidiando envío; no una caída del comercio electrónico.</p></div></div>
<h2>Escenarios a 12 meses (diciembre 2027) — precio = UPA 2027e × múltiplo</h2>{tbl(['Caso', 'Prob.', 'Ventas 2027e', 'Margen op.', 'UPA', 'P/U', 'Precio', 'Retorno', 'Supuestos'], scen_rows)}
<div class="twocol"><div class="chartbox"><b>Precio · probabilidad · retorno por escenario</b>{scen_bars()}<small>US$ por acción; retorno desde {usd(P, 2)}; probabilidades de juicio propio (30/50/20), <b>no calibradas</b>.</small></div><div><div class="callout"><b>Retorno esperado ponderado:</b> {pc(er, 1, True)}; precio esperado {usd(ep, 1)} frente a {usd(P, 2)}. <b>Margen de seguridad vs. base:</b> {(1 - P / M['po']) * 100:.1f}%. Sin retornos anualizados ni netos de impuestos (GBM/MX).</div><p class="note">Cálculo: Σ(prob × precio)/100 = {ep:.1f}; retorno = {ep:.1f}/{P:.2f} − 1. Ventas 2027e = ventas 2026e propias ({n0(f26['rev'])}) × (1 + crecimiento: 24% / 28% / 33%). Utilidad neta = utilidad operativa × {M9['2026']['ni']/M9['2026']['oi']:.3f} (razón de 9M 2026); acciones {SH:.3f} m. Ilustraciones, no pronósticos ni valor intrínseco.</p></div></div>'''

def zone_chart(zones, scen_lines, w=270, h=150, lo=None, hi=None, prefix='Tramo '):
    """Zonas de entrada (copia de gbm_v22/gbm_lib.zone_chart, v2.3; prefix opcional). zones=[(nombre, precio, color)]; scen_lines=[(nombre, precio, color, dy)]."""
    vals = [z[1] for z in zones] + [s[1] for s in scen_lines]; lo = lo if lo is not None else min(vals) * .85; hi = hi if hi is not None else max(vals) * 1.06
    top, bot, left, right = 8, h - 8, 34, w - 6; Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top); s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    step = max(10, int((hi - lo) / 6 / 10) * 10)
    for v in range(int(lo // step * step) + step, int(hi) + 1, step): s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(v) + 2, f'{v}', 5.6, 400, '#555', 'end')
    for z in zones:
        nm, v, col = z[:3]; zdy = z[3] if len(z) > 3 else -2.5
        s += f'<rect x="{left}" y="{Y(v):.1f}" width="{right-left}" height="{bot-Y(v):.1f}" fill="{col}" opacity=".10"/><line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="4 3"/>' + txt(left + 4, Y(v) + zdy, f'{prefix}{nm} · US${v:,.0f}', 6.2, 700, col)
    for nm, v, col, dy in scen_lines: s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width=".9"/>' + txt(right, Y(v) + dy, f'{nm} US${v:,.0f}', 6, 700, col, 'end')
    return s + '</svg>'

# ================================================================== PAGINA 8
score_rows = [[a, b_, f'{c}/{d}'] for a, b_, c, d in SCORE['items']]
sma50, sma200 = TECH['sma50'], TECH['sma200']; ser = TECH['series']
acct = PORT['total']; wk = PORT['weights']
zones = [['Zona razonable (plan vigente)', '1,320 – 1,500', 'Mantener; sin compras agresivas (precio actual dentro de la zona)'], ['Primer tramo de compra', '1,320.57', 'Solo si GMV/TPV ≥ 20% y margen &gt; 5%; 5% del valor de la posición'], ['Segundo tramo', '1,173.84', 'Cohortes de crédito estables; 8%'], ['Recorte parcial / revisión', '≥ 1,907', 'Si UPA y margen no aceleran; 10% de los títulos originales'], ['Recortar por concentración', 'peso &gt; 30% de la cuenta', 'Con MELI + MSFT &gt; 45% de la cuenta'], ['Invalidación fundamental', 'cualquier precio', 'Mora &gt; 8%, margen &lt; 5% dos trimestres, emisión defensiva, fraude o regulación destructiva']]
p8 = f'''<div class="twocol p8cols"><div><h2>Historia en Vboveda</h2><p><b>Posición existente y ancla del portafolio.</b> Hay ficha SEC, análisis del 2026-10-31, revisión del 2026-11-19 (mantener; sin ruptura de tesis) y plan de posición del 2026-11-26. Posición: {PORT['titles']:.5f} títulos, costo reconstruido US${PORT['cost']:,.2f} (promedio US${PORT['avg_cost']:,.2f}). A {usd(P, 2)} vale US${PORT['meli_value']:,.2f}: <b>{PORT['pnl']:+,.2f} USD ({PORT['pnl_pct']:+.1f}%)</b> frente al costo. Lo que ya compré o el costo no son razones para comprar o mantener hoy.</p>
<h2>Filtro inicial</h2>{tbl(['Criterio', 'Resultado'], [['Liderazgo / cuota', 'Pasa: líder en comercio electrónico y fintech de la región; sin serie primaria de cuota (sin dato)'], ['Márgenes', 'Alerta: margen operativo de 6.3% (9.8% hace un año); la empresa lo explica como inversión'], ['Insiders', 'Pasa con salvedad: 1 compra pequeña, 0 ventas; el fideicomiso de Galperin redujo su participación de 7.0% a 6.7%'], ['Guía vs. consenso', 'Sin guía formal; UPA T3 de 8.83 contra ~9.27 esperado por analistas (según la revisión del 11-19)'], ['Veredicto del filtro', '<b>Pasa con alertas</b> (margen y crédito)']])}
<h2>Conviction Score</h2>{tbl(['Criterio', 'Evidencia', 'Puntos'], score_rows)}<p><b>Total {SCORE['total']}/100</b>. El score ordena evidencia, <b>no es probabilidad ni sustituye el juicio</b>: penaliza lo que hoy es débil (margen, flujo libre y deuda neta con fondeo del crédito), aunque el negocio crece 45%. El ROIC sin el fondeo del crédito sería {FN['roic_alt']}%; aun con esa interpretación el score seguiría bajo 60.</p>
<h2>Técnico</h2><p>Precio {usd(P, 2)} (intradía) vs. cierres completos al {TECH['as_of']}: SMA50 US${sma50:,.2f}, SMA200 US${sma200:,.2f} (pendiente 20 sesiones {TECH['sma200_slope_20d_pct']:+.1f}%), RSI14 Wilder {TECH['rsi14']}. Precio {TECH['price_vs_sma200_pct']:.1f}% bajo SMA200 y {TECH['price_vs_sma50_pct']:.1f}% bajo SMA50: <b>contexto bajista, señal para no agregar</b>, no veto fundamental ni prueba de valor barato. Mínimo 52 sem. US${TECH['lo52']:,.2f} ({TECH['lo52_date']}); un cierre sostenido sobre la SMA50 (~US${sma50:,.0f}) invalidaría la lectura bajista.</p>
<div class="chartbox"><b>Precio con SMA50 y SMA200 (US$) — 130 sesiones</b>{price_chart(ser['dates'], ser['price'], bands=[('SMA50', ser['sma50'], CORAL), ('SMA200', ser['sma200'], TEAL)], w=270, h=125, ymin=1200, ymax=2300, marks=[('2026-11-20', 'Mín.', RED)])}{rsi_chart(ser['dates'], ser['rsi14'], w=270, h=60)}<small>Azul = precio; naranja = SMA50; verde azulado = SMA200. Yahoo Chart, cierres completos hasta 2026-12-08.</small></div></div>
<div><h2>Encaje en la cartera (corte 2026-12-04, MELI repreciado)</h2><p>Cartera: {', '.join(f'{k} {v:.1f}%' for k, v in wk.items())} sobre acciones visibles (US${PORT['stock_value']:,.2f}); cash US${PORT['cash']:.0f}; total de referencia US${acct:,.2f}. <b>MELI pesa {PORT['w_total']:.1f}% de la cuenta</b>; MELI + MSFT {PORT['msft_meli_total']:.1f}%, cerca del límite conjunto de ~45%. Las ponderaciones vienen de capturas, no de saldos en vivo; las otras posiciones no se repreciaron.</p>
<p><b>Compara con la posición más débil:</b> ZETA (8.0%) es la de menor tamaño; MELI es la mayor y la de mejor crecimiento, así que no hay razón para rotar capital hacia ella. <b>No propongo rotación.</b> Por concentración, tampoco agregar: la compra solo cabe con el plan escalonado.</p>
<h2>Mapa de precios (plan vigente)</h2>{tbl(['Zona', 'Precio', 'Condición'], zones)}<p class="note">No son órdenes ni stops. Un precio más bajo hace más barata la acción, no automáticamente mejor.</p>
<div class="chartbox"><b>Zonas de entrada frente a mis escenarios (US$)</b>{zone_chart([('Tramo 1.º', 1320.57, BLUE), ('Tramo 2.º', 1173.84, SAGE, 7.5)], [('Hoy', P, RED, -3), ('PO base', M['po'], BLUE, -3), ('Bajista', items[0]['price'], CORAL, -3), ('Alcista', items[2]['price'], TEAL, -3), ('Recorte parcial', 1907, NAVY, -3)], h=118, lo=800, hi=2550, prefix='')}<small>Líneas de tramo = límite inferior de compra del plan vigente (1.º US$1,320.57; 2.º US$1,173.84); la zona razonable del plan es 1,320–1,500: se marca solo su límite inferior de compra (el tope, 1,500, queda entre Hoy y PO base). Recorte parcial ≥ US$1,907. Escenarios de 12 meses del reporte.</small></div>
<h2>Decisión</h2><p><b>MANTENER</b>: no agregar a US$1,444 (9% por encima del primer tramo del plan), no recortar (peso de {PORT['w_total']:.1f}% por debajo del umbral de 28–30%). Plan escalonado: primer tramo de US$76.55 (5% de la posición congelada) a US$1,320.57 si GMV/TPV ≥ 20% sin efecto cambiario y margen &gt; 5%; revisar tras el T4 2026. Todo hipotético; no se ha ejecutado ninguna compra.</p>
<h2>Salida</h2><p><b>Total:</b> desaceleración que rompa el caso base, manipulación contable futura, salida del CEO o del presidente ejecutivo sin sucesión clara, crisis de liquidez, fraude, pérdida sostenida de cuota, o pérdidas crediticias que consuman la utilidad. <b>Parcial:</b> precio &gt; US$1,907 con UPA y margen sin acelerar, o peso &gt; 30%. <b>Revisión inmediata</b> (no stop): −20% desde el precio actual sin cambio fundamental.</p>
<h2>Sesgos y confianza</h2>{ul(['<b>Costo hundido y anclaje:</b> el costo promedio (US$1,780) y el máximo de US$2,613 no son referencias de valor; lo que importa es una UPA UDM de US$37.', '<b>«Ya cayó mucho» (−45% vs máximo):</b> el precio cayó más que la utilidad (UPA 2026e −7%), pero el múltiplo bajado no elimina el riesgo de margen y crédito.', '<b>Propiedad y concentración:</b> como ancla de cartera, la confirmación favorece lo que ya tengo; busco señales de margen y crédito, no de precio.'])}
<p><b>Acción: MANTENER.</b> Confianza: <b>media</b> — alta en el negocio, baja en la trayectoria del margen y del crédito. <b>Qué vigilar:</b> (1) margen operativo del T4 2026; (2) mora de 15–90 días y provisiones/cartera; (3) GMV y TPV sin efecto cambiario en Brasil y México. <b>Qué cambiaría mi opinión:</b> margen de 8% o más con mora estable me haría considerar agregar; margen menor a 5% o mora sobre 8% me llevaría a pausar compras y reducir.</p></div></div>'''

# ================================================================== PAGINA 9
src_rows = [['8-K EX-99.1 y carta a accionistas T3 2026', '2026-11-04', 'Estados, segmentos, NIMAL, mora, FCF ajustado, deuda neta', 'sec.gov/Archives/edgar/data/1099590/000109959026000027'],
            ['10-Q T3 2026', '2026-11-05', 'Cartera por producto, deuda, contingencias fiscales, notas 2036', '…/000109959026000029'], ['10-K 2025', '2026-02-25', 'Estados anuales; SEC companyfacts FY2022–FY2025', '…/000109959026000006'],
            ['8-K Items 1.01/8.01 (notas 2036)', '2026-09-10 / 09-14', 'Emisión de US$1.0 mil M a 5.850%', '…/000114036126036136, …/000114036126036495'], ['DEF 14A', '2026-04-23', 'Accionistas, derechos de voto, compensación (LTRP)', '…/000109959026000010'],
            ['Schedule 13G/13G/A y 13D/A', '2026-05-06, 05-14, 06-18', 'Baillie Gifford, Capital Research, Galperin Trust', '…/000108887526000027, …/000142284826000061, …/000143774926021169'],
            ['Forms 3/4/5', '2026-06-01 a 2026-12-09', 'Compras y ventas insider', 'data/insiders.json'], ['Yahoo Chart (MELI, AMZN, SE, NU, SPY)', '2026-12-09', 'Precios diarios; intradía MELI', 'query1.finance.yahoo.com/v8/finance/chart'],
            ['S&amp;P Global vía StockAnalysis', '2026-12-09', 'Consenso: 25 analistas, objetivo promedio US$2,130; estimados 2026–2027', 'stockanalysis.com/stocks/meli/forecast/'],
            ['Notas propias de Vboveda', '2026-10-31 a 2026-12-04', 'Plan de posición, revisión del 11-19, corte de portafolio', 'Plan de posicion - MercadoLibre (MELI); Portafolio de Inversion'], ['Prensa (Journal ARTA, Neofeed, Bloomberg Línea)', '2025-11 a 2026-12-04', 'Contexto de precio y competencia; <b>no verificado en filings</b>', 'ver nota de control']]
p9 = f'''<h2>Metodología aplicada</h2>{ul([
'Método vigente de análisis de acciones (Vboveda, 2026-12-04): consulta de historia, SEC como fuente primaria, filtro inicial, score de 100 puntos, valoración con dos métodos, catalizadores, riesgos, pre-mortem y mapa de precios; plantilla GBM v2.1 de nueve páginas, adaptada a una posición existente.',
'Cifras de resultados: 8-K EX-99.1 del 2026-11-04 y 10-Q del T3 2026 (presentado el 2026-11-05). UDM = FY2025 − 9M 2025 + 9M 2026; T4 2025 = FY2025 − 9M 2025.',
'FY2026e propio: nueve meses reales + T4 con ingresos implícitos del consenso (US$41.82 mil M − 29.76 mil M) y margen operativo de 6.5%; la utilidad neta se deriva con la razón de nueve meses (0.676). Escenarios 2027: ventas = 2026e × (1 + g); utilidad operativa = ventas × margen; UPA = utilidad neta ÷ 50.697 m acciones.',
'ROIC = NOPAT (utilidad operativa UDM × (1 − 25.5%)) ÷ (deuda neta de la empresa + patrimonio). Por ser una empresa con crédito, el ROIC no es la métrica natural; se muestra ROE y valor en libros como segundo método.',
'P/U histórico: precio al 31-dic ÷ UPA diluida GAAP del ejercicio; 2018–2020 sin UPA positiva. Pares: UPA del último ejercicio disponible en SEC companyfacts.',
'Técnico: SMA50/SMA200 y RSI14 (Wilder) sobre cierres diarios completos hasta 2026-12-08; precio actual intradía separado.'])}
<h2>Conviction Score y zonas</h2><p>Calidad 80: ROIC &gt; 15% (20), FCF positivo y creciente (20), deuda/EBITDA &lt; 2x (20), ingresos &gt; 15% (20). Descuento 20: PEG &lt; 1.5 (10), upside a consenso &gt; 25% (10). Sin dato = 0. Resultado: {SCORE['total']}/100. Las zonas de compra vienen del plan de posición vigente (2026-11-26), que se citó sin modificar.</p>
<h2>Fuentes y fecha de corte (2026-12-09)</h2>{tbl(['Fuente', 'Fecha', 'Usado para', 'Dónde'], src_rows)}
<h2>Divergencias y limitaciones</h2>{ul([
'<b>Efectivo y deuda:</b> la deuda neta de la empresa (US$8.0 mil M) incluye el fondeo del crédito; no es comparable con la de una empresa no financiera. Por eso el ratio deuda/EBITDA de 2.04x da 0 puntos, aunque la deuda corporativa (notas) es de US$2.25 mil M.',
'<b>Flujo libre:</b> la empresa define un flujo libre ajustado (US$443 m en 9M 2026) que resta crecimiento del crédito y fondos de clientes; el flujo operativo bruto (US$8.7 mil M) no se usa como medida de valor.',
'<b>Consenso:</b> objetivo promedio de US$2,130 (25 analistas); estimados de S&amp;P Global; varias firmas recortaron objetivo tras el T3 (BofA 2,400→2,000; Morgan Stanley 2,450→2,350; Citi 2,050→1,900; UBS 1,750→1,600).',
'<b>Sin dato:</b> cuota de mercado, consenso trimestral, estimados forward de pares, tenencia actual de Galperin Trust en acciones, fecha oficial del reporte del T4 2026 (estimada), flujo libre anual ajustado.',
'<b>Probabilidades de escenarios:</b> de juicio propio, no calibradas; los estimados 2026–2027 son derivaciones sencillas, no un modelo completo.',
'<b>Portafolio:</b> pesos y efectivo provienen de capturas del 2026-12-04 informadas por el usuario; MELI se repreció a la cotización intradía. Comisiones, spread, tipo de cambio e impuestos: por confirmar.'])}
<div class="callout"><b>Vboveda Research</b> — Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.<br>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. <b>No soy asesor financiero; la decisión es tuya.</b></div>'''

pages = [page(1, 'MercadoLibre, Inc. (MELI)', p1, 'Perspectiva NEUTRAL: gran negocio, margen en contracción; MANTENER y no agregar', 'Portada y tesis'),
         page(2, 'Ventajas, barreras y economía', p2, 'Ecosistema de comercio y fintech: crece 45%, la utilidad no acompaña', 'Ventajas y economía'),
         page(3, 'Valuación', p3, f'PO 12m base {usd(M["po"])}: UPA 2027e {usd(M["po_eps"], 2)} × {M["po_mult"]}x', 'Valuación'),
         page(4, 'Información financiera', p4, '', 'Datos de la acción y estados'), page(5, 'Consenso, precio y alcance', p5, '', 'Consenso y declaraciones'),
         page(6, 'Negocio y salud financiera', p6, '', 'Extensión Vboveda'), page(7, 'Macro, riesgos y escenarios', p7, '', 'Extensión Vboveda'),
         page(8, 'Análisis personal y decisión', p8, 'Acción: MANTENER · plan escalonado condicionado, no ejecutado', 'Extensión Vboveda'), page(9, 'Metodología, fuentes y declaraciones', p9, '', 'Extensión Vboveda')]
doc = '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>MercadoLibre (MELI) — Reporte tipo GBM 2026-12-09</title><style>' + css + '</style></head><body>' + ''.join(pages) + '</body></html>'
out = OUT / 'MELI_gbm_2026-12-09.html'; out.write_text(doc, encoding='utf-8'); print(out, len(doc), 'paginas', len(pages))
