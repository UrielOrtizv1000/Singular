# -*- coding: utf-8 -*-
"""Genera el reporte AAPL gbm (9 paginas carta) desde data/aapl_input.json. Reutiliza helpers SVG/CSS de ../nvda_2026-12-09/build_nvda.py.
Ejecutar: python model_aapl.py && python build_aapl.py ; PDF con Chrome headless (--print-to-pdf)."""
import base64, html, json, math, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / 'data' / 'aapl_input.json', encoding='utf-8'))
OUT = HERE / 'render'; OUT.mkdir(exist_ok=True)
FONT = base64.b64encode((HERE.parent / 'data' / 'plex-400.woff2').read_bytes()).decode()
M, FN, H, SCN, SCORE, PORT, TECH, META, ENT = D['market'], D['financials'], D['history'], D['scenarios'], D['score'], D['portfolio'], D['technical'], D['meta'], D['entry']
CONS = M['consensus']; P = M['price']; items = SCN['items']
TEAL, BLUE, TURQ, CORAL, RED, NAVY, SAGE, LAV, GREY, PALE = '#006A7C', '#3E5DA8', '#2AB09E', '#E07C44', '#A43A43', '#1A2740', '#6F927D', '#B5B9DF', '#E3E3E3', '#F4F6F8'
_src = open(HERE.parent / 'nvda_2026-12-09' / 'build_nvda.py', encoding='utf-8').read()
def _seg(a, b): i = _src.index(a); return _src[i:_src.index(b, i)]
exec(_seg('def e(x):', '# ------------------------------------------------------------------ numeros base'), globals())
exec(_seg('# ------------------------------------------------------------------ SVG', '# ================================================================== PAGINA 1').replace("txt(8, py - 2.5, f'Precio hoy", "txt(8, 8, f'Línea punteada = precio hoy"), globals())
_css_src = _src[_src.index("css = f'''@font-face"):_src.index('pages = [')]
exec(_css_src, globals())
FYd, T, Q, CAT, GEO, BS, ZN = FN['FY'], FN['TTM'], FN['Q'], FN['CAT'], FN['GEO'], FN['BS'], ENT['zones']
SH = M['shares_m']; base = items[1]; potential = M['po_potential_pct']; cap_t = M['market_cap_m'] / 1e6
ACC = PORT['acct']; w_acc = ACC['after_deposit']
INS = json.load(open(HERE / 'data' / 'insiders.json', encoding='utf-8'))
BRK = json.load(open(HERE / 'data' / 'berkshire_13f.json', encoding='utf-8'))

# ---------------------------------------------------------------- comprobaciones
assert abs(M['market_cap_m'] - P * SH) < 2
assert abs(M['po'] - M['po_eps'] * M['po_mult']) < 1 and all(abs(s['price'] - s['eps'] * s['multiple']) < 1 for s in items)
assert sum(s['prob'] for s in items) == 100
assert abs(sum(s['prob'] * s['price'] for s in items) / 100 - SCN['expected_price']) < .06
assert abs(M['po_potential_pct'] - (M['po'] / P - 1) * 100) < .06
assert sum(v[0] for v in CAT.values()) == FYd['FY2026']['rev'] and sum(v[0] for v in GEO.values()) == FYd['FY2026']['rev']
assert sum(CONS['ratings'].values()) == CONS['n'] == 44
assert abs(sum(ENT['tranches_pct'].values()) - ENT['max_pct']) < 1e-9
assert abs(ENT['max_usd'] - ENT['max_pct'] / 100 * w_acc) < 1
assert BS['net_cash'] == BS['cash'] + BS['ms_cur'] + BS['ms_nc'] - BS['cp'] - BS['td_cur'] - BS['td_nc']
sales = [x for x in INS if x.get('code') == 'S']; buys = [x for x in INS if x.get('code') == 'P']
sale_usd = sum(x['shares'] * x['price'] for x in sales); sale_sh = sum(x['shares'] for x in sales); n10 = sum(1 for x in sales if x['tenb5_1'])
non10 = [x for x in sales if not x['tenb5_1']]; non10_usd = sum(x['shares'] * x['price'] for x in non10)
assert not buys
svc_share = CAT['Servicios'][0] / FYd['FY2026']['rev'] * 100; svc_gm_share = 93943 / FYd['FY2026']['gp'] * 100; iph_share = CAT['iPhone'][0] / FYd['FY2026']['rev'] * 100
pe_ttm = FN['pe']['ttm']; pe27 = FN['pe']['fy27c']; pe28c = FN['pe']['fy28c']; pe28b = FN['pe']['fy28b']
med_pe = H['pe_median_10y']; pev = M['price_events']
def rx(a, b): return (pev[b] / pev[a] - 1) * 100

def rev_oi_chart(cats, rev, oi, om, w=270, h=150):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 22, h - 22, 8, w - 8; ymax = max(rev) * 1.1; n = len(cats); step = (right - left) / n; bw = step * .34
    Y = lambda v: bot - v / ymax * (bot - top)
    for i, c in enumerate(cats):
        cx = left + step * i + step / 2
        s += f'<rect x="{cx-bw-1:.1f}" y="{Y(rev[i]):.1f}" width="{bw:.1f}" height="{bot-Y(rev[i]):.1f}" fill="{BLUE}"/>' + txt(cx - bw / 2 - 1, Y(rev[i]) - 3, f'{rev[i]/1000:,.0f}', 5.8, 700, '#111', 'middle')
        s += f'<rect x="{cx+1:.1f}" y="{Y(oi[i]):.1f}" width="{bw:.1f}" height="{bot-Y(oi[i]):.1f}" fill="{TURQ}"/>' + txt(cx + bw / 2 + 1, Y(oi[i]) - 3, f'{oi[i]/1000:,.0f}', 5.8, 700, TEAL, 'middle')
        s += f'<rect x="{cx-12:.1f}" y="3" width="24" height="11" rx="2.5" fill="{GREY}"/>' + txt(cx, 11.2, f'{om[i]:.1f}%', 6, 400, '#111', 'middle') + txt(cx, bot + 9, c, 6, 400, '#444', 'middle')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

def zone_chart(w=270, h=150):
    """Precio con zonas de entrada A/B/C, caso bajista/base y precio actual (eje vertical = precio)."""
    lo, hi = 190, 420; top, bot, left, right = 8, h - 8, 34, w - 6; Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for v in range(200, 421, 40): s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(v) + 2, f'{v}', 5.6, 400, '#555', 'end')
    for nm, v, col in [('C', ZN['C']['price'], TURQ), ('B', ZN['B']['price'], SAGE), ('A', ZN['A']['price'], BLUE)]:
        s += f'<rect x="{left}" y="{Y(v):.1f}" width="{right-left}" height="{bot-Y(v):.1f}" fill="{col}" opacity=".10"/>' + f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="4 3"/>' + txt(left + 4, Y(v) - 2.5, f'Tramo {nm} · US${v:,.0f}', 6.2, 700, col)
    for nm, v, col, dy in [('Hoy', P, RED, -3), ('PO base', M['po'], BLUE, -3), ('Bajista', items[0]['price'], CORAL, 8), ('Alcista', items[2]['price'], TEAL, -3)]:
        s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width=".9"/>' + txt(right, Y(v) + dy, f'{nm} US${v:,.0f}', 6, 700, col, 'end')
    return s + '</svg>'

def growth_bars(rows, w=270, h=78):
    """Barras divergentes de crecimiento por categoria. rows = [(nombre, ventas_FY26_mmdd, crecimiento_%)]; admite negativos."""
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; lw, zx = 96, 126; mx = max(abs(r[2]) for r in rows); sc = 40 / mx; y = 4; bh = 9
    s += f'<line x1="{zx}" y1="1" x2="{zx}" y2="{h-1}" stroke="#999" stroke-width=".5"/>'
    for nm, rev, g in rows:
        bw = abs(g) * sc; x0 = zx if g >= 0 else zx - bw; col = TURQ if g >= 5 else (BLUE if g >= 0 else CORAL)
        s += txt(0, y + 7, e(nm), 6.3) + f'<rect x="{x0:.1f}" y="{y}" width="{max(bw, .6):.1f}" height="{bh}" fill="{col}"/>'
        s += txt(zx + bw + 3 if g >= 0 else zx + 3, y + 7.2, f'{g:+.1f}%', 6.3, 700) + txt(w, y + 7.2, f'US${rev/1000:,.1f} mil M · {rev/FYd["FY2026"]["rev"]*100:.0f}%', 5.8, 400, '#555', 'end'); y += bh + 4.6
    return s + '</svg>'

EVENTS = [('2026-04-20', 'Anuncio Ternus (04-20)', 'start', 9), ('2026-07-31', 'Resultados T3 (07-30/31)', 'start', 9), ('2026-11-03', 'Resultados T4 (11-02/03)', 'end', 18), ('2026-11-09', 'Bonos (11-09)', 'start', 9)]
def wide_price_chart(dates, px, lines, zones, events=EVENTS, w=540, h=116, ymin=225, ymax=380):
    """Precio 12m a todo el ancho: lineas (consenso, PO base, minimo), zonas A/B/C como lineas y marcas de eventos. Etiquetas de lineas en el margen derecho con separacion minima."""
    top, bot, left, right = 22, h - 16, 24, w - 92; X = lambda i: left + (right - left) * i / (len(px) - 1); Y = lambda v: bot - (v - ymin) / (ymax - ymin) * (bot - top)
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for v in range(ymin if ymin % 20 == 0 else ymin + 20 - ymin % 20, ymax + 1, 20): s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(v) + 2, f'{v}', 5.6, 400, '#555', 'end')
    seen = set()
    for i in range(0, len(dates), 21):
        s += txt(X(i), bot + 9, dates[i][2:7], 5.5, 400, '#555', 'middle')
    labs = []
    for nm, v, col, dash in list(lines) + list(zones):
        s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width=".9" stroke-dasharray="{dash}"/>'; labs.append([Y(v), nm, col])
    labs.append([Y(px[-1]), f'Hoy {px[-1]:,.2f}', RED]); labs.sort(); prev = -99
    for l in labs:
        l[0] = max(l[0], prev + 6.6); prev = l[0]
    for yy, nm, col in labs: s += txt(right + 4, yy + 2, nm, 5.8, 700, col)
    s += f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(px))}" fill="none" stroke="{BLUE}" stroke-width="1.3"/>'
    for d, lab, anc, ly in events:
        if d in dates:
            i = dates.index(d); x = X(i); s += f'<line x1="{x:.1f}" y1="12" x2="{x:.1f}" y2="{Y(px[i]):.1f}" stroke="{NAVY}" stroke-width=".5" stroke-dasharray="1.5 1.5"/><circle cx="{x:.1f}" cy="{Y(px[i]):.1f}" r="2.3" fill="{CORAL}"/>' + txt(x + (-2 if anc == 'end' else 2), ly, lab, 5.6, 700, NAVY, anc)
    s += f'<circle cx="{X(len(px)-1):.1f}" cy="{Y(px[-1]):.1f}" r="2.4" fill="{RED}"/>' 
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

# ================================================================== PAGINA 1
geo_seg = [(n, v[0]) for n, v in GEO.items()]; cat_seg = [(n, v[0]) for n, v in CAT.items()]
growth = [(f'{n}', (v[0] / v[1] - 1) * 100) for n, v in CAT.items()]
p1 = f'''<!--b:kpis--><div class="kpis"><span><b>PO 12m (base propio):</b> {usd(M['po'])}</span><span><b>Potencial:</b> {pc(potential, 1, True)}</span><span><b>Capitalización:</b> US${cap_t:.2f} billones</span><span><b>Precio:</b> {usd(P, 2)} (cierre 12-09)</span></div>
<div class="twocol p1cols"><div class="left"><!--b:titular--><p class="hero">Negocio extraordinario a un precio que ya lo reconoce: margen operativo de 33%, flujo libre de US$136 mil M y caja neta de US$57 mil M, pero a {pe_ttm}x utilidades, el múltiplo más alto de sus últimos diez cierres de ejercicio. Mi caso base rinde {pc(potential, 0, True)} a 12 meses desde hoy.</p>
<!--b:quien_es--><h2>¿Quién es Apple?</h2><p>Diseña y vende el iPhone, Mac, iPad, Apple Watch y AirPods, y monetiza esa base instalada con Servicios: App Store, iCloud, publicidad, pagos, música y TV, además de los acuerdos de licencia de búsqueda. Ejemplo concreto: quien compra un iPhone suele quedarse en el ecosistema (iCloud, iMessage, Watch) y paga cada mes por servicios que cuestan a Apple una fracción del precio.</p>
<!--b:resultados--><p>Ejercicio fiscal 2026 (cerrado el 2026-09-26; 8-K del 2026-11-02 y 10-K del 2026-11-03): ventas US$478,834 millones (+15.1%), utilidad operativa US$158,063 millones (margen 33.0%), utilidad neta US$132,175 millones y UPA US$8.98 (+20.4%). El cuarto trimestre creció +11.7% con UPA US$2.10 (+13.5%); la empresa dice que un punto de margen bruto del T4 vino de reembolsos de aranceles.</p>
<!--b:dona_mezcla-->{donut(cat_seg, '478.8', 'US$ mil M · FY2026', h=128, colors=[BLUE, TURQ, CORAL, NAVY, SAGE])}<p class="note">Ventas por categoría, FY2026 (10-K). iPhone pesa {iph_share:.0f}% de las ventas y Servicios {svc_share:.0f}% de ventas pero {svc_gm_share:.0f}% del margen bruto.</p>
<!--b:barras_crecimiento--><h2>Crecimiento por categoría, FY2026 vs. FY2025 (%)</h2>{hbars(growth, h=62, unit='%', dec=1, label_w=118)}
<p class="note">iPhone +21% por modelos Pro; Mac +12.5%; iPad y Wearables planos (10-K, MD&amp;A).</p>
<h2>Cifras clave del ejercicio (US$ m)</h2>{tbl(['Concepto', 'FY2025', 'FY2026', 'Variación'], [[lbl, n0(FYd['FY2025'][k]), n0(FYd['FY2026'][k]), f"{(FYd['FY2026'][k]/FYd['FY2025'][k]-1)*100:+.1f}%"] for lbl, k in [('Ventas', 'rev'), ('Utilidad operativa', 'oi'), ('Utilidad neta', 'ni'), ('Flujo libre', 'fcf')]] + [['UPA diluida (US$)', f"{FYd['FY2025']['eps']:.2f}", f"{FYd['FY2026']['eps']:.2f}", f"{(FYd['FY2026']['eps']/FYd['FY2025']['eps']-1)*100:+.1f}%"]])}<p class="note">10-K y 8-K EX-99.1; flujo libre = flujo operativo − compras de propiedad, planta y equipo.</p>
<h2>Entrada y posición máxima (resumen)</h2>{tbl(['Zona', 'Precio', 'Retorno base / esperado', 'P/U FY27e'], [['Hoy', usd(P, 2), f"{ZN['ahora']['base_ret']:+.0f}% / {ZN['ahora']['exp_ret']:+.0f}%", f"{ZN['ahora']['pe_fy27c']}x"]] + [[f'Tramo {k}', f"US${ZN[k]['price']:.0f} ({ZN[k]['vs_now']:+.0f}%)", f"{ZN[k]['base_ret']:+.0f}% / {ZN[k]['exp_ret']:+.0f}%", f"{ZN[k]['pe_fy27c']}x"] for k in 'ABC'])}<p class="note">Máximo {ENT['max_pct']:.0f}% de la cuenta (≈US${ENT['max_usd']:,.0f} tras el depósito del 12-30): A {ENT['tranches_pct']['A']}% · B {ENT['tranches_pct']['B']}% · C {ENT['tranches_pct']['C']}%. Detalle en la página 8; nada ejecutado.</p></div>
<aside class="panel"><!--b:tesis--><h2 class="teal">Tesis de inversión</h2><ol>
<li><b>Calidad de primer nivel.</b> ROIC alto (≈{FN['roic_gross']:.0f}% sobre capital bruto), flujo libre +{(T['fcf']/FYd['FY2025']['fcf']-1)*100:.0f}% en FY26, deuda/EBITDA {FN['debt_ebitda']:.2f}x y recompra neta que reduce las acciones 1.6% al año.</li>
<li><b>El motor es Servicios.</b> {svc_share:.0f}% de las ventas con margen bruto de 76%: aporta {svc_gm_share:.0f}% de la utilidad bruta y crece 13% con poca capital invertido.</li>
<li><b>Pero el precio descuenta casi todo.</b> {pe_ttm}x UPA UDM, {pe27}x la UPA FY27e de consenso (US${CONS['fy27_eps']:.2f}, solo +4.9% porque FY26 incluyó reembolsos de aranceles) y rendimiento de flujo libre de {FN['fcf_yield_pct']:.1f}%. El consenso necesita ~{M['implied_mult_cons']:.0f}x la UPA FY28e para justificar su objetivo.</li></ol>
<!--b:valuacion--><h2 class="teal">Valuación</h2><p>PO 12m base = UPA FY2028e US${M['po_eps']:.2f} × {M['po_mult']}x = <b>{usd(M['po'])}</b> ({pc(potential, 1, True)}). Retorno esperado ponderado {pc(SCN['expected_return_pct'], 1, True)} (25/50/25, probabilidades de juicio propio, <b>no calibradas</b>). Confianza: <b>media</b>.</p>
<!--b:riesgos--><h2 class="teal">Cinco riesgos</h2><ul>
<li><b>Múltiplo:</b> una compresión de 39x a 30x resta ~23% aunque las utilidades crezcan.</li>
<li><b>Aranceles y costos:</b> memoria más cara, inventarios que se duplicaron (US$14.5 mil M) y cadena en China/India.</li>
<li><b>Regulación y litigios:</b> DOJ (monopolio de smartphones), DMA de la UE, Epic y pagos de Google por búsqueda.</li>
<li><b>Ejecución:</b> Siri AI, iPhone Duo y nuevo CEO desde el 2026-09-01.</li>
<li><b>Concentración:</b> iPhone = {iph_share:.0f}% de las ventas; China Mayor US$82 mil M (+28%).</li></ul>
<!--b:accion_sugerida--><div class="verdict"><b>Acción sugerida: ESPERAR</b>; no comprar a {usd(P, 2)}. Zonas de entrada: A US${ZN['A']['price']:.0f} · B US${ZN['B']['price']:.0f} · C US${ZN['C']['price']:.0f}; posición máxima {ENT['max_pct']:.0f}% de la cuenta (página 8).</div>
<!--b:salida--><h2 class="teal">Qué rompería la tesis (salida)</h2><ul>
<li><b>Desaceleración:</b> ventas por debajo de +5% a/a dos trimestres seguidos, o Servicios por debajo de +10%.</li>
<li><b>Manipulación contable futura:</b> reexpresión, debilidad material del control interno u opinión no limpia de EY (hoy: opinión limpia y control efectivo).</li>
<li><b>Inestabilidad con la dirección:</b> salida de John Ternus (CEO desde 09-01), del CFO Kevan Parekh o conflicto con Tim Cook como presidente ejecutivo.</li>
<li><b>Propio (regulatorio):</b> una orden que quite a Apple el cobro del App Store o los pagos de búsqueda de Google y baje el margen bruto de Servicios por debajo de 72%.</li></ul>
<!--b:cronologia--><h2 class="teal">Cronología reciente</h2>{tbl(['Fecha', 'Hecho', 'Cierre'], [
['2026-04-20', 'Cook pasa a presidente ejecutivo; Ternus será CEO (8-K)', usd(pev['2026-04-20'], 2)], ['2026-04-30', 'Resultados T2 y nueva recompra de US$100 mil M', usd(pev['2026-04-30'], 2)],
['2026-11-02', 'Resultados T4 FY26 (tras el cierre)', usd(pev['2026-11-02'], 2)], ['2026-11-03', f"10-K; primera sesión con resultados ({rx('2026-11-02', '2026-11-03'):+.1f}%)", usd(pev['2026-11-03'], 2)],
['2026-11-09', 'Colocación de bonos por US$7.5 mil M (8-K)', usd(pev['2026-11-09'], 2)], ['2026-12-09', 'Último cierre completo', usd(pev['2026-12-09'], 2)]])}</aside></div>'''

# ================================================================== PAGINA 2
cats = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26']; ys = ['FY2022', 'FY2023', 'FY2024', 'FY2025', 'FY2026']
rev_s = [FYd[y]['rev'] for y in ys]; oi_s = [FYd[y]['oi'] for y in ys]; om_s = [o / r * 100 for o, r in zip(oi_s, rev_s)]
geo_rows = [[n, n0(v[0]), f'{(v[0]/v[1]-1)*100:+.1f}%', f'{v[0]/FYd["FY2026"]["rev"]*100:.1f}%', n0(v[2]), f'{v[2]/v[0]*100:.1f}%'] for n, v in GEO.items()]
cat_rows = [[n, n0(v[0]), n0(v[1]), f'{(v[0]/v[1]-1)*100:+.1f}%', f'{v[0]/FYd["FY2026"]["rev"]*100:.1f}%'] for n, v in CAT.items()] + [['<b>Total</b>', f'<b>{n0(FYd["FY2026"]["rev"])}</b>', f'<b>{n0(FYd["FY2025"]["rev"])}</b>', f'<b>{(FYd["FY2026"]["rev"]/FYd["FY2025"]["rev"]-1)*100:+.1f}%</b>', '<b>100.0%</b>']]
shares_s = [FYd[y]['dil'] for y in ys]; ret_s = [FYd[y]['bb'] + FYd[y]['div'] for y in ys]

qual_rows = [[y.replace('FY20', 'FY'), f"{FYd[y]['oi']/FYd[y]['rev']*100:.1f}%", f"{FYd[y]['fcf']/FYd[y]['rev']*100:.1f}%", f"{FYd[y]['fcf']/FYd[y]['ni']*100:.0f}%", f"{FYd[y]['sbc']/FYd[y]['rev']*100:.1f}%", f"{FYd[y]['rev']/FYd[ys[max(0, ys.index(y)-1)]]['rev']*100-100:+.1f}%" if y != 'FY2022' else 'n/d', f"{FYd[y]['eps']:.2f}"] for y in ys]
growth_rows = [(n, v[0], (v[0] / v[1] - 1) * 100) for n, v in CAT.items()]
fcf_s = [FYd[y]['fcf'] for y in ys]; capex_pct = [FYd[y]['capex'] / FYd[y]['rev'] * 100 for y in ys]; cum_total = sum(fcf_s)
assert all(FYd[y]['cfo'] - FYd[y]['capex'] == FYd[y]['fcf'] for y in ys)
p2 = f'''<div class="twocol"><div><!--b:ventajas--><h2>Ventajas competitivas</h2>{ul([
'<b>Base instalada y ecosistema:</b> la empresa reporta una base de dispositivos activos en máximo histórico en todas las categorías y regiones; cambiar de iPhone implica perder iMessage, Watch, AirPods y iCloud (costo de cambio).',
f'<b>Servicios de margen alto:</b> margen bruto de 76.2% frente a 39.3% en productos; US$93.9 mil M de utilidad bruta ({svc_gm_share:.0f}% del total) con +13% de ventas por publicidad y nube.',
'<b>Marca y poder de precio:</b> el margen bruto de productos subió de 36.8% a 39.3% por mezcla Pro y reembolsos de aranceles, aun con memoria más cara.',
'<b>Disciplina de capital:</b> US$102 mil M devueltos en FY26 (recompras US$86.4 mil M + dividendos US$15.7 mil M) = 75% del flujo libre.'])}
<!--b:barreras--><h2>Barreras de entrada</h2>{ul([
'<b>Escala en la cadena:</b> compromisos de manufactura por US$89.7 mil M (US$82.7 mil M a menos de 12 meses): pocos competidores pueden comprometer ese volumen; también es dependencia (el 10-K advierte «volatilidad y presión a la baja» en márgenes).',
'<b>Integración de hardware, software y servicios:</b> seis plataformas propias (iOS a visionOS) y un canal de pagos y distribución difíciles de replicar con la misma base de clientes.'])}</div>
<div><!--b:donde_crece--><h2>Dónde crece (ventas por categoría y crecimiento FY26)</h2>{growth_bars(growth_rows)}
<p class="note">Barras = variación FY26 vs. FY25; a la derecha, ventas FY26 y % del total (suma US$478.8 mil M, +15.1%). iPhone aporta {(CAT['iPhone'][0]-CAT['iPhone'][1])/(FYd['FY2026']['rev']-FYd['FY2025']['rev'])*100:.0f}% del aumento de ventas del año y Servicios {(CAT['Servicios'][0]-CAT['Servicios'][1])/(FYd['FY2026']['rev']-FYd['FY2025']['rev'])*100:.0f}% (cálculo propio con el 10-K); no hay dato primario de cuota de mercado.</p>
<h2>Qué la hace menos defendible de lo que parece</h2>{ul([
'<b>Servicios depende de dos fuentes bajo escrutinio:</b> comisiones del App Store (Epic, DMA, DOJ) y pagos de Google como buscador predeterminado (remedios en apelación, 10-K).',
'<b>IA:</b> I+D = 10% de ventas (8% en 2024) y dependencia de terceros para cómputo y modelos (el 10-K cita «compute»).',
'<b>Wearables, Hogar e iPad:</b> planos dos años; el crecimiento descansa en iPhone y Servicios.'])}</div></div>
<!--b:flujo_libre_grafica--><h2>Evolución del flujo libre de efectivo</h2><p>Flujo libre = flujo operativo − compras de propiedad, planta y equipo. Barras = ventas (US$ mil M); línea = flujo libre; etiqueta gris = CAPEX ÷ ventas. El flujo libre FY26 (US$136.1 mil M, +38%) rebotó tras caer en FY25, con CAPEX de solo {capex_pct[-1]:.1f}% de las ventas, el nivel más bajo de los cinco años.</p>
<div class="twocol"><div class="chartbox"><b>Ventas (barras) y flujo libre (línea) — US$ miles de millones</b>{combo_fcf(cats, rev_s, fcf_s, capex_pct, h=110)}<small>Ejercicios al fin de septiembre. Fuente: 10-K y SEC companyfacts.</small></div>
<div class="chartbox"><!--b:fcf_acumulado--><b>Flujo libre acumulado como % de la capitalización actual</b>{stacked_cum(cats, fcf_s, M["market_cap_m"], h=110)}<small>FY22–FY26: US${cum_total/1000:,.1f} mil M = {cum_total/M['market_cap_m']*100:.1f}% de US${M['market_cap_m']/1e6:.2f} billones; cada segmento es el flujo libre del año.</small></div></div>
<!--b:compromisos_fuera_balance--><h2>Compromisos y exposición fuera de balance (US$ mil M, al 2026-09-26)</h2>{tbl(['Concepto', 'Total', 'A 12 meses', 'Qué implica'], [
['Compromisos de manufactura (componentes y ensamblaje)', '89.7', '82.7', 'No cancelables en lo comprometido; riesgo de pronosticar mal la demanda (inventarios ya +154%)'],
['Otras obligaciones de compra (proveedores, contenido, distribución, activos)', '27.3', '9.9', 'Obligaciones no cancelables; 10-K, liquidez y recursos de capital'],
['Arrendamientos fijos', '17.8', '2.8', 'Oficinas, centros de datos, manufactura y tiendas'],
['Bonos nuevos (8-K del 2026-11-09)', '7.5', 'n/d', 'Posterior al cierre del ejercicio; 4.650%–5.350% fijos, 2028–2036; no está en el balance de arriba'],
['Contingencias DOJ, DMA y Epic', 'sin cuantificar', 'n/d', 'El 10-K no estima pérdida; multa UE de €500 m (abr-2025) apelada'],
['Recompra autorizada (US$14.0 + US$100.0)', '114.0', 'discrecional', 'No obliga a comprar un mínimo; ASR de US$10.0 mil M ya ejecutado']])}
<!--b:calidad_utilidades--><h2>Indicadores de calidad de las utilidades</h2>{tbl(['Ejercicio', 'Margen operativo', 'Margen de flujo libre', 'Flujo libre ÷ utilidad neta', 'Compensación en acciones ÷ ventas', 'Crec. ventas', 'UPA (US$)'], qual_rows)}<p class="note">Conversión a caja cercana a 100% y compensación en acciones de 2.9% de las ventas (US$13.8 mil M en FY26): parte de las recompras compensa esa dilución. Recompras + dividendos: US${ret_s[-1]/1000:.1f} mil M en FY26. FY22: crecimiento n/d.</p>'''

# ================================================================== PAGINA 3
ep, er = SCN['expected_price'], SCN['expected_return_pct']
pg = [[usd(pr, 0), f'{(pr/P-1)*100:+.0f}%', f'{(M["po"]/pr-1)*100:+.0f}%', f'{(ep/pr-1)*100:+.0f}%', f'{(items[0]["price"]/pr-1)*100:+.0f}%', f'{(items[2]["price"]/pr-1)*100:+.0f}%', f'{pr/CONS["fy27_eps"]:.1f}x', f'{T["fcf"]/(pr*SH)*100:.1f}%'] for pr in (352, 330, 310, 300, 285, 265, 245, 225)]
xs = [f'FY{e[2:4]}' for e in H['fy_ends']]
series = [('AAPL', H['pe_apple_same'], BLUE, 1.9), ('MSFT', H['pe_peers']['MSFT'], CORAL, 1.1), ('GOOGL', H['pe_peers']['GOOGL'], TURQ, 1.1), ('AMZN', H['pe_peers']['AMZN'], SAGE, 1.1)]
mult_grid = [22, 24, 27, 30, 33, 36]
eps_cols = [('Bajista FY28e', items[0]['eps']), ('Base FY28e', M['po_eps']), ('Consenso FY28e', CONS['fy28_eps']), ('Alcista FY28e', items[2]['eps'])]
rows = []
for m in mult_grid:
    r = [f'<b>{m}x</b>']
    for nm, v in eps_cols:
        r.append(f'<span class="{"hl" if (m == M["po_mult"] and abs(v - M["po_eps"]) < 1e-9) else ""}">{usd(v * m)}</span>')
    rows.append(r)
req = lambda m, r: P * (1 + r) / m
inv_rows = [[f'{m}x', f'{P/m:.2f}', f'{req(m,.10):.2f}', f'{req(m,.15):.2f}', 'sí' if req(m, .10) <= CONS['fy28_eps'] else 'no', 'sí' if req(m, .10) <= items[2]['eps'] else 'no'] for m in (27, 30, 33, 36)]
p3 = f'''<!--b:callout_po--><div class="callout"><b>Precio objetivo a 12 meses (caso base propio): {usd(M['po'])}.</b> UPA FY2028e {usd(M['po_eps'], 2)} × múltiplo {M['po_mult']}x = {usd(M['po'])}; potencial {pc(potential, 1, True)} desde {usd(P, 2)}. Retorno esperado ponderado {pc(SCN['expected_return_pct'], 1, True)}. Apple cierra su ejercicio en septiembre: en diciembre de 2027 el mercado pagará sobre los 12 meses siguientes = FY2028 (oct-2027 a sep-2028).</div>
<!--b:que_descuenta--><h2>¿Qué descuenta el mercado?</h2><p>A {usd(P, 2)} paga {pe_ttm}x la UPA GAAP FY26 (US${T['eps']:.2f}), {pe27}x la UPA FY27e de consenso (US${CONS['fy27_eps']:.2f}) y {pe28c}x la FY28e (US${CONS['fy28_eps']:.2f}). La mediana de P/U al cierre de los últimos diez ejercicios es {med_pe}x y la actual ({H['pe_apple_same'][-1]}x con el precio del 2026-11-10) es el máximo de la serie. El consenso (objetivo US${CONS['pt_mean']:.0f}) supone ~{M['implied_mult_cons']:.0f}x la UPA FY28e: acepta que el múltiplo se quede cerca de lo actual. Mi base usa {M['po_mult']}x, por encima de la mediana de diez años pero por debajo del nivel actual.</p>
<div class="twocol p3cols"><!--b:pu_historico--><div class="chartbox"><b>P/U 45 días después del cierre de cada ejercicio de Apple (x)</b>{multi_line(xs, series, 80, ytick=20)}<small>Precio ÷ UPA diluida GAAP del último 10-K ya presentado, medido 45 días después de cada cierre de Apple (MSFT cierra en junio); valores &gt; 80x recortados y AMZN sin punto cuando la UPA no es comparable.</small></div>
<div><!--b:comparables--><b class="tt">Comparables — P/U más reciente (x)</b>{tbl(['Empresa', 'Último dato', 'Valor'], [['Apple (AAPL)', 'FY26 (sep-2026)', f"{H['pe_apple_same'][-1]}x"], ['Microsoft (MSFT)', 'FY a jun-2026', f"{H['pe_peers']['MSFT'][-1]}x"], ['Alphabet (GOOGL)', 'FY2025', f"{H['pe_peers']['GOOGL'][-1]}x"], ['Amazon (AMZN)', 'FY2025', f"{H['pe_peers']['AMZN'][-1]}x"], ['Mediana AAPL 10 años', 'FY17–FY26', f'{med_pe}x']])}
<p class="note">Todos al 2026-11-10 con la UPA GAAP del último 10-K presentado; no son P/U forward de pares (sin dato forward verificado).</p></div></div>
<!--b:sensibilidad--><h2>Matriz de sensibilidad UPA FY2028e × múltiplo (US$ por acción)</h2>{tbl(['Múltiplo / UPA'] + [f'{n}<br>{u:.2f}' for n, u in eps_cols], rows, 'sens')}
<p class="note">Caso base resaltado ({usd(M['po_eps'], 2)} × {M['po_mult']}x = {usd(M['po'])}). Precio actual {usd(P, 2)}: solo 33x con UPA alcista y 36x con UPA base, de consenso o alcista lo superan; con 30x ninguna lo alcanza.</p>
<!--b:segundo_metodo--><h2>Segundo método: flujo libre y valor de empresa</h2><p>Capitalización US${M['market_cap_m']/1e6:.2f} billones; caja y valores US${BS['cash_total']/1000:.1f} mil M menos deuda US${BS['debt']/1000:.1f} mil M = caja neta US${BS['net_cash']/1000:.1f} mil M; valor de empresa US${M['ev_m']/1e6:.2f} billones = {FN['ev_ebitda']}x EBITDA (UO + D&amp;A US${T['ebitda']/1000:.0f} mil M). Flujo libre FY26 US${T['fcf']/1000:.1f} mil M = <b>{FN['fcf_yield_pct']:.2f}%</b> de rendimiento sobre capitalización; con recompras y dividendos, el retorno al accionista es {FN['bb_div']/M['market_cap_m']*100:.1f}% anual. Los bonos que Apple colocó en noviembre pagan 4.65%–5.35%, bastante más que ese rendimiento: el precio exige crecimiento.</p>
<!--b:valuacion_inversa--><h2>Valuación inversa: ¿qué UPA FY2028 necesita el precio actual?</h2>{tbl(['Múltiplo de salida', 'UPA para 0%', 'UPA para +10%', 'UPA para +15%', '+10% con consenso (10.57)', '+10% con alcista (11.30)'], inv_rows)}
<p class="note">«sí» = esa UPA basta para ganar 10%. UPA requerida = precio × (1 + retorno) ÷ múltiplo de salida. Si en dic-2027 el mercado paga 30x, para ganar 10% hace falta una UPA FY28 de {req(30, .10):.2f}, {(req(30, .10)/CONS['fy28_eps']-1)*100:.0f}% por encima del consenso.</p>
<!--b:retorno_por_precio--><h2>Retorno a 12 meses según el precio de entrada</h2>{tbl(['Precio de compra', 'vs. hoy', 'Retorno base', 'Retorno esperado', 'Retorno bajista', 'Retorno alcista', 'P/U FY27e consenso', 'Rend. flujo libre'], pg)}<p class="note">Cada fila divide mis precios de escenario a diciembre 2027 (bajista {usd(items[0]['price'])}, base {usd(M['po'])}, alcista {usd(items[2]['price'])}; esperado {usd(ep, 0)}) entre el precio de compra; sin dividendos (≈0.3% anual).</p>'''

# ================================================================== PAGINA 4
cols = ['FY2023', 'FY2024', 'FY2025', 'FY2026', 'FY2027e c.', 'FY2028e c.']
def v_(k): return [FYd[y][k] for y in ['FY2023', 'FY2024', 'FY2025', 'FY2026']]
rev_v = v_('rev') + [CONS['fy27_rev'], CONS['fy28_rev']]; prev_rev = [FYd['FY2022']['rev']] + v_('rev')[:-1] + [FYd['FY2026']['rev'], CONS['fy27_rev']]
gm_v = [FYd[y]['gp'] / FYd[y]['rev'] * 100 for y in ['FY2023', 'FY2024', 'FY2025', 'FY2026']] + [CONS['fy27_gm'], None]
oi_v = v_('oi') + [CONS['fy27_oi'], None]; ni_v = v_('ni') + [CONS['fy27_ni'], None]; eps_v = v_('eps') + [CONS['fy27_eps'], CONS['fy28_eps']]
fcf_v = [FYd[y]['fcf'] for y in ['FY2023', 'FY2024', 'FY2025', 'FY2026']] + [150020, None]
def row(label, vals, f=lambda v: f'{v:,.0f}'): return [label] + [('n/d' if v is None else f(v)) for v in vals]
est_rows = [row('Ventas', rev_v), row('Variación (%)', [r / p * 100 - 100 for r, p in zip(rev_v, prev_rev)], lambda v: f'{v:+.1f}%'), row('Margen bruto', gm_v, lambda v: f'{v:.1f}%'),
            row('Utilidad operativa', oi_v), row('Margen operativo', [None if o is None else o / r * 100 for o, r in zip(oi_v, rev_v)], lambda v: f'{v:.1f}%'),
            row('Utilidad neta', ni_v), row('UPA (US$)', eps_v, lambda v: f'{v:.2f}'), row('Flujo operativo', v_('cfo') + [None, None]), row('Flujo libre', fcf_v),
            row('Recompras + dividendos', [FYd[y]['bb'] + FYd[y]['div'] for y in ['FY2023', 'FY2024', 'FY2025', 'FY2026']] + [None, None])]
ret = M['returns_pct']
bal_rows = [['Efectivo y valores (corto + largo)', n0(BS['cash_total'])], ['Cuentas por cobrar + no comerciales', n0(BS['ar'] + BS['vendor_nt'])], ['Inventarios (US$5,718 m en 2025)', n0(BS['inv'])], ['Activos intangibles (US$11,093 m en 2025)', n0(BS['intang'])],
            ['Total activos', n0(BS['ta'])], ['Cuentas por pagar', n0(BS['ap'])], ['Deuda (papel comercial + bonos)', n0(BS['debt'])], ['Patrimonio (US$73,733 m en 2025)', n0(BS['equity'])]]
sales_big = sorted(sales, key=lambda x: -x['shares'] * x['price'])
# puente de caja FY26 (8-K EX-99.1, estado de flujos)
BR = dict(cfo=145097, capex=9041, buy_ms=54945, mat=34815, sold=14280, inv_oth=2389, taxes_ns=6793, div=15721, bb=86390, debt=12396, cp=5911, fin_oth=235, chg=371)
BR['fcf'] = BR['cfo'] - BR['capex']; BR['ms_net'] = BR['buy_ms'] - BR['mat'] - BR['sold']
assert BR['fcf'] == FYd['FY2026']['fcf'] and BR['div'] == FYd['FY2026']['div'] and BR['bb'] == FYd['FY2026']['bb']
assert BR['fcf'] - BR['ms_net'] - BR['inv_oth'] - BR['div'] - BR['bb'] - BR['taxes_ns'] - BR['debt'] - BR['cp'] - BR['fin_oth'] == BR['chg']
bridge_rows = [['Flujo operativo', n0(BR['cfo']), ''], ['− Compras de propiedad, planta y equipo (CAPEX)', f"({n0(BR['capex'])})", ''], ['<b>= Flujo libre</b>', f"<b>{n0(BR['fcf'])}</b>", '100%'],
    ['− Valores negociables netos (54,945 − 34,815 − 14,280) y otras inversiones (2,389)', f"({n0(BR['ms_net'] + BR['inv_oth'])})", f"{(BR['ms_net'] + BR['inv_oth'])/BR['fcf']*100:.1f}%"],
    ['− Dividendos y equivalentes', f"({n0(BR['div'])})", f"{BR['div']/BR['fcf']*100:.1f}%"], ['− Recompras de acciones', f"({n0(BR['bb'])})", f"{BR['bb']/BR['fcf']*100:.1f}%"],
    ['− Impuestos por acciones entregadas a empleados', f"({n0(BR['taxes_ns'])})", f"{BR['taxes_ns']/BR['fcf']*100:.1f}%"], ['− Repago de bonos (12,396) y papel comercial (5,911)', f"({n0(BR['debt'] + BR['cp'])})", f"{(BR['debt'] + BR['cp'])/BR['fcf']*100:.1f}%"],
    ['− Otros de financiamiento', f"({n0(BR['fin_oth'])})", f"{BR['fin_oth']/BR['fcf']*100:.1f}%"], ['<b>= Cambio en efectivo</b>', f"<b>+{n0(BR['chg'])}</b>", '']]
# insiders por persona (Forms 4, sin compras)
def _who(o): return {'COOK TIMOTHY D': 'Tim Cook', 'Ternus John': 'John Ternus', 'Khan Sabih': 'Sabih Khan', 'LEVINSON ARTHUR D': 'Arthur Levinson', 'Newstead Jennifer': 'Jennifer Newstead', 'Parekh Kevan': 'Kevan Parekh', 'Borders Ben': 'Ben Borders', "O'BRIEN DEIRDRE": "Deirdre O'Brien"}.get(o, o)
_role = {'Tim Cook': 'Presidente ejecutivo', 'John Ternus': 'CEO', 'Sabih Khan': 'COO', 'Arthur Levinson': 'Director', 'Jennifer Newstead': 'SVP, GC y asuntos gubernamentales', 'Kevan Parekh': 'CFO', 'Ben Borders': 'Contador principal', "Deirdre O'Brien": 'SVP'}
ins_rows = []
for who in sorted({_who(x['owner']) for x in INS}, key=lambda w: -sum(x['shares'] * x['price'] for x in sales if _who(x['owner']) == w)):
    ss = [x for x in sales if _who(x['owner']) == who]; oth = [x for x in INS if _who(x['owner']) == who and x['code'] in ('F', 'G')]
    if not ss: continue
    plan = 'sí' if all(x['tenb5_1'] for x in ss) else ('no' if not any(x['tenb5_1'] for x in ss) else 'parcial')
    ins_rows.append([who, _role[who], str(len(ss)), n0(sum(x['shares'] for x in ss)), f"{sum(x['shares'] * x['price'] for x in ss)/1e6:.2f}", plan, f"{sum(x['shares'] for x in oth if x['code'] == 'F'):,.0f}", f"{sum(x['shares'] for x in oth if x['code'] == 'G'):,.0f}"])
assert sum(int(r[2]) for r in ins_rows) == len(sales) and abs(sum(float(r[4]) for r in ins_rows) - sale_usd / 1e6) < .05 * len(ins_rows)
p4 = f'''<div class="twocol p4cols"><div><!--b:ficha_accion--><h2>Información de la acción</h2>{tbl(['Dato', 'Valor'], [['Precio (cierre 2026-12-09)', usd(P, 2)], ['Acciones (m, 2026-10-23)', f'{SH:,.1f}'], ['Capitalización (US$ m)', n0(M['market_cap_m'])], ['Valor de empresa (US$ m)', n0(M['ev_m'])], ['Caja neta (US$ m)', n0(BS['net_cash'])],
['Beta 2 años vs SPY / vs QQQ', f"{M['beta_2y']:.2f} / {M['beta_qqq']:.2f}"], ['Correl. 2 años con MSFT / GOOGL / AMZN', f"{M['corr']['MSFT']:.2f} / {M['corr']['GOOGL']:.2f} / {M['corr']['AMZN']:.2f}"], ['Volumen prom. 3M (m)', f"{M['avg_vol_3m_m']:.1f}"],
['Rango 52 sem. (cierres)', f"{usd(TECH['lo52'], 2)} – {usd(TECH['hi52'], 2)}"], ['Distancia al máximo 52 sem.', pc(TECH['drawdown_from_hi_pct'], 1, True)], ['Dividendo trimestral / rendimiento', f"US$0.27 / {1.08/P*100:.2f}%"]])}
<!--b:retornos-->{tbl(['Rend. 1M', '3M', '6M', '1A', '3A', '5A'], [[pc(ret[k], 1, True) for k in ['1M', '3M', '6M', '1A', '3A', '5A']]])}<p class="note">Retornos de precio al 2026-12-09 (Yahoo Chart, sin dividendos). Máximo retroceso de 10 años: {pc(M['ten_year_max_dd_pct'], 1)} (cierres, {M['ten_year_max_dd_date']}); el último, {pc(M['dd_episodes'][-1][4], 1)} de dic-2024 a abr-2025.</p>
<!--b:multiplos--><h2>Múltiplos</h2>{tbl(['Métrica', 'Valor', 'Base'], [['P/U UDM GAAP', f'{pe_ttm}x', f"UPA {usd(T['eps'], 2)}"], ['P/U FY27e consenso', f'{pe27}x', f"UPA {CONS['fy27_eps']}"], ['P/U FY28e consenso', f'{pe28c}x', f"UPA {CONS['fy28_eps']}"], ['VE/EBITDA UDM', f"{FN['ev_ebitda']}x", f"EBITDA {n0(T['ebitda'])}"], ['Rend. flujo libre', f"{FN['fcf_yield_pct']:.2f}%", f"FCF {n0(T['fcf'])}"], ['PEG (P/U ÷ crec. UPA)', f"{FN['peg']:.2f}", f"UPA {FN['eps_growth']:.1f}%"]])}
<!--b:balance--><h2>Balance al 2026-09-26 (US$ m)</h2>{tbl(['Renglón', 'Importe'], bal_rows)}<p class="note">Bonos nuevos por US$7,500 m el 2026-11-09 (4.650%–5.350%, vencimientos 2028–2036): no incluidos arriba. Término de deuda al corto plazo US$9,906 m.</p>
<!--b:accionistas--><h2>Principales accionistas</h2>{tbl(['Titular', 'Acciones', '%', 'Fuente'], [['The Vanguard Group', '1,415.8 m', '9.63%', 'Proxy 2026-01-08 (dato jun-2025); en 2026 reportó 0% tras reorganización'], ['Vanguard Capital Management', '1,099.2 m', '7.48%', '13G 2026-04-29 (31-mar-2026)'], ['BlackRock', '1,043.7 m', '7.10%', 'Proxy (dato dic-2023, desactualizado)'],
 ['Berkshire Hathaway', f"{BRK['aapl_shares']/1e6:,.1f} m", f"{BRK['aapl_shares']/1e6/SH*100:.2f}%", f"13F al {BRK['period']}: US${BRK['aapl_value_usd']/1e9:.1f} mil M = {BRK['aapl_pct']:.0f}% de su cartera 13F"], ['Directores y ejecutivos (12)', '9.08 m', '0.06%', 'Proxy 2026-01-08']])}
</div>
<div><!--b:estimados--><h2>Estimados y resultados (US$ m)</h2>{tbl(['Renglón'] + cols, est_rows)}<p class="note">FY2023–FY2026 reportados (SEC). FY2027e–FY2028e: consenso S&amp;P Global (UPA no-GAAP; flujo libre FY27e US$150.0 mil M, 34 analistas). FY2026 incluye reembolsos de aranceles aún no cuantificados para el año completo (T4: ~US$0.05 por acción y ~1 punto de margen bruto): <b>sin dato</b> para el total anual.</p>
<!--b:puente_flujo--><h2>Puente: flujo operativo a efectivo, FY2026 (US$ m)</h2>{tbl(['Concepto', 'US$ m', '% del flujo libre'], bridge_rows)}<p class="note">Fuente: 8-K EX-99.1 del 2026-11-02, estado de flujos de efectivo. Recompras + dividendos = {(BR['bb']+BR['div'])/BR['fcf']*100:.0f}% del flujo libre; el resto lo financió con repagos de deuda (US${(BR['debt']+BR['cp'])/1000:.1f} mil M) y compras netas de valores. El 10-K reporta recompras de US$85.8 mil M (base de liquidación) frente a US$86.4 mil M en caja.</p>
<!--b:insiders--><h2>Insiders (Forms 4, 2026-06-01 a 2026-12-09)</h2><p><b>Compras en mercado abierto: 0.</b> Ventas: {len(sales)} transacciones, {sale_sh/1e3:,.0f} mil acciones, ≈US${sale_usd/1e6:,.1f} millones; {n10} de {len(sales)} bajo planes 10b5-1; sin plan: {len(non10)} ventas por ≈US${non10_usd/1e6:.1f} m (Levinson y Khan).</p>
{tbl(['Insider', 'Cargo', 'Ventas', 'Acciones vendidas', 'US$ m', '10b5-1', 'Retenidas (F)', 'Donadas (G)'], ins_rows)}<p class="note">US$ m = acciones × precio de cada Form 4. Retenidas (código F) = acciones que la empresa retiene para impuestos al liberarse RSU; Donadas (G); ninguna es venta en mercado. Patrón habitual en Apple (tramos de RSU y ventas programadas): <b>no lo uso como señal</b>, pero tampoco hay compras de confianza.</p>
<!--b:recompras_deuda--><h2>Recompras y deuda</h2><p>Autorización: US$14.0 mil M restantes del programa de mayo-2025 más US$100 mil M anunciados el 2026-04-30; ASR de US$10.0 mil M ejecutados (33 m de acciones). Acciones en circulación −1.6% a/a. Deuda de US${BS['debt']/1000:.1f} mil M frente a US${BS['cash_total']/1000:.1f} mil M en efectivo y valores.</p></div></div>'''

# ================================================================== PAGINA 5
raw = json.load(open(HERE / 'data' / 'AAPL_chart.json'))['chart']['result'][0]
allp = [(dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat(), c) for t, c in zip(raw['timestamp'], raw['indicators']['quote'][0]['close']) if c is not None and dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat() <= META['cutoff']]
CL = dict(allp); yr = allp[-252:]; rdates = [d for d, _ in yr]; rpx = [c for _, c in yr]
r_ = CONS['ratings']
def ratings_svg(w=250, h=84):
    order = [('Compra fuerte', r_['strong_buy'], TEAL), ('Compra', r_['buy'], TURQ), ('Mantener', r_['hold'], LAV), ('Venta', r_['sell'], CORAL), ('Venta fuerte', r_['strong_sell'], RED)]
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; mx = max(v for _, v, _ in order); y = 4
    for nm, v, col in order:
        bw = 130 * v / mx; s += txt(0, y + 8, nm, 6.4) + f'<rect x="64" y="{y}" width="{max(bw, .8):.1f}" height="10" fill="{col}"/>' + txt(64 + bw + 3, y + 8, f'{v}', 6.6, 700); y += 15
    return s + '</svg>'
cons_rows = [['Ventas FY2027 (US$ m)', n0(CONS['fy27_rev']), n0(base['rev']) + ' (FY28)', 'n/a', 'Mi FY28 ≈ consenso FY28 (571,340): diferencia ' + f"{(base['rev']/CONS['fy28_rev']-1)*100:+.1f}%"],
             ['UPA FY2027 (US$)', f"{CONS['fy27_eps']:.2f}", 'sin estimado', 'n/a', 'Consenso +4.9% vs FY26 (sin repetir reembolsos)'], ['UPA FY2028 (US$)', f"{CONS['fy28_eps']:.2f}", f"{base['eps']:.2f}", f"{(base['eps']/CONS['fy28_eps']-1)*100:+.1f}%", 'Margen op. 31.2% propio vs ~31% implícito'],
             ['Objetivo a 12 meses (US$)', f"{CONS['pt_mean']:,.0f}", f"{M['po']:,.0f}", f"{(M['po']/CONS['pt_mean']-1)*100:+.1f}%", f"Consenso paga ~{M['implied_mult_cons']:.0f}x FY28e; yo {M['po_mult']}x"]]
react = [['Resultados T4 FY26 (tras el cierre del 11-02)', '2026-11-02/03', usd(CL['2026-11-02'], 2), usd(CL['2026-11-03'], 2), f"{rx('2026-11-02','2026-11-03'):+.1f}%"],
         ['Resultados T3 FY26 (07-30)', '2026-07-30/31', usd(CL['2026-07-30'], 2), usd(CL['2026-07-31'], 2), f"{(CL['2026-07-31']/CL['2026-07-30']-1)*100:+.1f}%"],
         ['Anuncio Cook→Ternus (04-17/20)', '2026-04-17/20', usd(pev['2026-04-17'], 2), usd(pev['2026-04-20'], 2), f"{rx('2026-04-17','2026-04-20'):+.1f}%"],
         ['Bonos US$7.5 mil M (colocación)', '2026-11-05/09', usd(CL['2026-11-05'], 2), usd(CL['2026-11-09'], 2), f"{(CL['2026-11-09']/CL['2026-11-05']-1)*100:+.1f}%"]]
fc = [[a, b_, c, d, e_] for a, b_, c, d, e_ in CONS['latest']]
p5 = f'''<!--b:consenso_texto--><h2>Consenso del mercado — 2026-12-09</h2><div class="twocol"><div><p><b>{CONS['n']} analistas</b> (S&amp;P Global Market Intelligence vía StockAnalysis.com, consultado el 2026-12-09, actualización del 12-08). Objetivo promedio <b>US${CONS['pt_mean']:.2f}</b> ({(CONS['pt_mean']/P-1)*100:+.1f}% vs. {usd(P, 2)}), mediana US${CONS['pt_median']:.0f}, rango US${CONS['pt_low']:.0f}–US${CONS['pt_high']:.0f}. Recomendación promedio: «Compra», pero 26 de 44 son compra y 18 mantener o vender. Las recomendaciones de compra bajaron de 28 (jul-2026) a 26.</p>
<p class="note">El objetivo promedio ya está en el precio ({(CONS['pt_mean']/P-1)*100:+.1f}%); mi PO base de {usd(M['po'])} queda {abs((M['po']/CONS['pt_mean']-1)*100):.0f}% por debajo. El objetivo más bajo (US${CONS['pt_low']:.0f}) está {abs((CONS['pt_low']/P-1)*100):.0f}% bajo el precio de hoy; cae entre mis tramos C (US${ZN['C']['price']:.0f}) y B (US${ZN['B']['price']:.0f}).</p></div>
<div class="chartbox"><!--b:recomendaciones--><b>Distribución por recomendación (n = {CONS['n']})</b>{ratings_svg()}<small>Compra fuerte 20 · Compra 6 · Mantener 12 · Venta 3 · Venta fuerte 3 (diciembre 2026).</small></div></div>
<!--b:grafica_precio_ancho--><div class="chartbox"><b>Precio de la acción, objetivos y zonas de entrada (US$) — últimos 12 meses, cierres diarios</b>{wide_price_chart(rdates, rpx, lines=[('Consenso ' + f"{CONS['pt_mean']:,.0f}", CONS['pt_mean'], TEAL, '4 3'), ('PO base ' + f"{M['po']:,.0f}", M['po'], CORAL, '4 3'), ('Mín. objetivos ' + f"{CONS['pt_low']:,.0f}", CONS['pt_low'], RED, '4 3')], zones=[('Zona A ' + f"{ZN['A']['price']:.0f}", ZN['A']['price'], BLUE, '1 2'), ('Zona B ' + f"{ZN['B']['price']:.0f}", ZN['B']['price'], SAGE, '1 2'), ('Zona C ' + f"{ZN['C']['price']:.0f}", ZN['C']['price'], TURQ, '1 2')])}<small>Cierres diarios (Yahoo Chart). Punteadas largas: consenso, mi PO base y objetivo más bajo; punteadas cortas: mis zonas A/B/C. Marcas: 2026-04-20 Ternus (8-K), 07-30/31 resultados T3, 11-02/03 resultados T4, 11-09 bonos (8-K).</small></div>
<!--b:revisiones--><h2>Últimas revisiones de analistas</h2>{tbl(['Casa', 'Recomendación', 'Acción', 'Objetivo US$', 'Fecha'], fc)}
<!--b:consenso_vs_propio--><h2>Consenso frente a mi estimación</h2>{tbl(['Métrica', 'Consenso', 'Mi estimación', 'Diferencia', 'Lectura'], cons_rows)}
<!--b:reaccion_eventos--><h2>Reacción del precio a cada evento (cierres, US$)</h2>{tbl(['Evento', 'Fecha', 'Cierre previo', 'Cierre', 'Variación'], react)}<p class="note">Causas de los movimientos no verificadas en filings; solo fechas y cierres. Máximo de cierre 52 sem.: {usd(TECH['hi52'], 2)} el {TECH['hi52_date']}; mínimo: {usd(TECH['lo52'], 2)} el {TECH['lo52_date']}.</p>
<!--b:banda_marca--><div class="contact"><div><b>Vboveda Research</b><br>Elaborado con IA personal<br>Formato inspirado en GBM Research</div><div><b>Alcance</b><br>Análisis personal de AAPL en modo comprar, con entrada futura: mapa de precios y posición máxima. Sin orden ejecutada.</div><div><b>Fecha de corte</b><br>2026-12-09 (cierre)<br>Próximo reporte: T1 FY27, fines de ene-2027 (estimada)</div></div>
<!--b:declaraciones--><h2>Declaraciones y límites</h2><div class="twocol"><p>Análisis de una sola persona asistida por IA con filings de la SEC (10-K, 8-K, DEF 14A, 13G/13F, Forms 4) y fuentes de mercado al corte. No es un reporte de GBM ni usa su marca. Confirma las cifras con la fuente antes de operar.</p><p>Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.<br>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.</p></div>'''

# ================================================================== PAGINA 6
qk = ['Q1FY25', 'Q2FY25', 'Q3FY25', 'Q4FY25', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26']; ql = ['T1 25', 'T2 25', 'T3 25', 'T4 25', 'T1 26', 'T2 26', 'T3 26', 'T4 26']
qrows = []
for i, k in enumerate(qk):
    prev = Q.get(k.replace('FY26', 'FY25')) if k.endswith('FY26') else None
    qrows.append([ql[i], n0(Q[k]['rev']), (f"{(Q[k]['rev']/prev['rev']-1)*100:+.1f}%" if prev else 'n/d'), n0(Q[k]['oi']), f"{Q[k]['oi']/Q[k]['rev']*100:.1f}%", n0(Q[k]['ni']), f"{Q[k]['eps']:.2f}"])
q4 = [['Productos', '82,904', '73,716', '+12.5%', 'iPhone +17.5%; Mac +23.7%'], ['Servicios', '31,573', '28,750', '+9.8%', 'Récord, pero desacelera frente a +13% del año'], ['Total ventas', '114,477', '102,466', '+11.7%', 'Mejor T4 de la historia'],
      ['Margen bruto', '54,820', '48,341', '+13.4%', '47.9% (≈1 punto por reembolso de aranceles)'], ['I+D', '11,730', '8,866', '+32.3%', 'IA; 10.2% de ventas'], ['SG&amp;A', '7,459', '7,048', '+5.8%', 'Apalancamiento operativo'],
      ['Utilidad operativa', '35,631', '32,427', '+9.9%', 'Margen 31.1% (31.6% hace un año)'], ['Utilidad neta', '30,711', '27,466', '+11.8%', 'Tasa efectiva 15.0% (16.3% hace un año)'], ['UPA diluida (US$)', '2.10', '1.85', '+13.5%', 'Incluye US$0.05 por reembolsos']]
assert 54820 - 19189 == 35631 and 82904 + 31573 == 114477
p6 = f'''<div class="twocol"><div><!--b:resumen_negocio--><h2>Resumen del negocio</h2><p>Cinco categorías de producto más Servicios, vendidas por canal propio y de terceros en cinco regiones. <b>Clasificación Lynch:</b> compounder maduro (crecimiento moderado, flujo estable, recompras agresivas). <b>Círculo de competencia:</b> alto; el modelo hardware + servicios y el flujo libre son legibles, pero la calidad de la estrategia de IA y los fallos regulatorios están fuera de lo que puedo verificar.</p>
<p>La utilidad por acción creció más rápido (+20%) que las ventas (+15%) por margen y recompras; en FY27 el consenso espera lo contrario: ventas +10%, UPA +5%.</p></div>
<div><!--b:salud_financiera--><h2>Salud financiera</h2><p>Bandera: <b>sólida; margen bajo vigilancia</b>. Caja neta US${BS['net_cash']/1000:.1f} mil M, ICFR efectivo, opinión limpia de EY (auditor desde 2009; una cuestión crítica de auditoría referida a la nota 8). Vigilar: inventarios +154% a US$14.5 mil M por lanzamientos (Duo, iPhone 18 Pro) y memoria; intangibles +83% a US$20.3 mil M; otras obligaciones no corrientes +US$12.8 mil M.</p></div></div>
<!--b:trimestres--><h2>Últimos ocho trimestres — US$ m (UPA GAAP en US$)</h2>{tbl(['Trimestre', 'Ventas', 'Crec. a/a', 'Util. operativa', 'Margen op.', 'Util. neta', 'UPA GAAP'], qrows)}<p class="note">T1 FY25–T4 FY26; T1 FY25 derivado como FY25 − nueve meses (confirmado contra suma anual). Crecimiento a/a solo cuando hay trimestre comparable en la tabla.</p>
<!--b:ultimo_trimestre--><h2>Último trimestre (T4 FY26), línea por línea (US$ m)</h2>{tbl(['Renglón', 'T4 FY26', 'T4 FY25', 'Var.', 'Qué significa'], q4)}<p class="note">Fuente: 8-K EX-99.1 del 2026-11-02. Servicios +9.8% en el T4 es la desaceleración que más importa para la tesis.</p>
<div class="twocol"><div><!--b:deuda_balance--><h2>Deuda y calidad del balance</h2>{tbl(['Deuda (US$ m, 2026-09-26)', 'Importe'], [['Papel comercial', n0(BS['cp'])], ['Bonos de corto plazo', n0(BS['td_cur'])], ['Bonos de largo plazo', n0(BS['td_nc'])], ['<b>Total deuda</b>', f"<b>{n0(BS['debt'])}</b>"]])}
{ul(['<b>Nuevos bonos (2026-11-09):</b> US$7.5 mil M en siete series (2 flotantes y 5 fijas de 4.650% a 5.350%, 2028–2036) colocados con Goldman, BofA, Deutsche y JPMorgan.',
'<b>Compromisos de manufactura:</b> US$89.7 mil M (US$82.7 mil M en 12 meses) y arrendamientos fijos US$17.8 mil M.',
'<b>Contingencias:</b> el 10-K no cuantifica pérdidas por DOJ, DMA ni Epic; la multa de la UE de €500 m (abril-2025) está apelada.'])}</div>
<div><!--b:graficas_trimestrales--><div class="chartbox"><b>Ventas trimestrales — US$ mil M</b>{spark_bars([Q[k]['rev'] for k in qk], ql, color=BLUE, h=92)}<small>T1 (dic) es el trimestre navideño y siempre es el mayor.</small></div>
<div class="chartbox"><b>Margen operativo trimestral (%)</b>{spark_bars([Q[k]['oi'] / Q[k]['rev'] * 100 for k in qk], ql, color=CORAL, h=92, div=1, dec=1, unit='%')}<small>Utilidad operativa ÷ ventas.</small></div></div></div>'''

# ================================================================== PAGINA 7
risks = [dict(name='Compresión de múltiplo (39x → ≤30x)', p=4, i=4, sig='P/U FY27e consenso sigue sobre 35x sin aceleración de UPA'),
         dict(name='Aranceles, memoria y cadena (China/India)', p=4, i=3, sig='Margen bruto &lt; 46% o inventarios creciendo más que ventas'),
         dict(name='Regulación: DOJ, DMA, Epic, pagos de Google', p=3, i=5, sig='Orden de cese de cobro App Store / fin de pagos de búsqueda'),
         dict(name='Ejecución IA y transición de CEO', p=3, i=4, sig='Retrasos de Siri AI; salida de ejecutivos clave'),
         dict(name='Concentración en iPhone y China Mayor', p=3, i=3, sig='iPhone &lt; 0% a/a en trimestre de lanzamiento')]
for r in risks: r['score'] = r['p'] * r['i']
risk_rows = [[str(i + 1), r['name'], f"{r['p']}", f"{r['i']}", f"{r['score']}", r['sig']] for i, r in enumerate(risks)]
scen_rows = [[s['name'], f"{s['prob']}%", n0(s['rev']), f"{s['om_pct']:.1f}%", f"{s['eps']:.2f}", f"{s['multiple']}x", usd(s['price']), f"{s['ret_pct']:+.1f}%", s['assumption']] for s in items]
ep, er = SCN['expected_price'], SCN['expected_return_pct']
p7 = f'''<div class="twocol"><div><!--b:vientos--><h2>Vientos de cola y de frente</h2>{ul([
'<b>Cola (+):</b> ciclo de iPhone Pro y el nuevo iPhone Duo; Siri AI como argumento de actualización; Servicios +13%; reembolsos de aranceles tras el fallo de la Corte Suprema del 2026-02-20; recompra de US$100 mil M adicionales.',
'<b>Frente (−):</b> aranceles Sección 301 y la investigación 232 de semiconductores; memoria y componentes más caros; DMA (la UE puede multar hasta 10% de las ventas globales); fallo contra Apple en Epic con prohibición de comisión en compras fuera de la app; apelación de remedios contra Google.',
'<b>Macro:</b> bonos de Apple a 4.65%–5.35% frente a rendimiento de flujo libre de 2.7%: el costo del dinero compite con la acción cara; Greater China +28% pero es la región políticamente más sensible.'])}
<!--b:catalizadores--><h2>Catalizadores 3–12 meses (máximo tres)</h2>{tbl(['Fecha', 'Evento', 'Signo'], [['~fines de ene-2027 (estimada)', 'Resultados T1 FY27: ¿iPhone Duo y 18 Pro mantienen +15%? ¿Servicios vuelve a +13%?', '±'], ['2027 (sin fecha)', 'Fallo/remedios DOJ y decisión final de la UE (Art. 6(4) DMA)', '−/±'], ['~fines de abr-2027', 'Resultados T2 FY27 y renovación de recompra', '±']])}
<!--b:mapa_riesgos--><h2>Mapa de riesgos</h2>{tbl(['#', 'Riesgo', 'P', 'I', 'P×I', 'Señal / umbral'], risk_rows)}</div>
<div><!--b:matriz_pxi--><div class="chartbox"><b>Matriz probabilidad × impacto (1–5)</b>{risk_matrix(risks)}<small>Valoración cualitativa propia; los números corresponden a la tabla.</small></div>
<!--b:alcista_bajista--><h2>Caso alcista vs. bajista</h2><p><b>Alcista:</b> el ciclo Duo/18 Pro y Siri AI llevan las ventas a US$590 mil M, el margen operativo a 32.5% y el mercado sigue pagando 35x: UPA {items[2]['eps']:.2f}, precio {usd(items[2]['price'])} ({items[2]['ret_pct']:+.1f}%). <b>Bajista:</b> sin ciclo, con memoria cara y comisiones recortadas, margen 29.5% y P/U 24x: UPA {items[0]['eps']:.2f}, precio {usd(items[0]['price'])} ({items[0]['ret_pct']:+.1f}%).</p>
<!--b:premortem--><p><b>Pre-mortem:</b> «Estamos en diciembre de 2027 y compré a US$352 y perdí 25%»: lo más probable es que la UPA creció poco (consenso +5% en FY27) mientras el múltiplo bajó de 39x a ~28x por tasas altas y por un fallo que redujo el cobro del App Store; no hizo falta una crisis para perder dinero.</p>
<!--b:escenarios_grafica--><div class="chartbox"><b>Precio · probabilidad · retorno por escenario</b>{scen_bars()}<small>US$ por acción; retorno desde {usd(P, 2)}; probabilidades 25/50/25 de juicio propio, <b>no calibradas</b>.</small></div></div></div>
<!--b:escenarios_tabla--><h2>Escenarios a 12 meses (dic-2027) — precio = UPA FY2028e × múltiplo</h2>{tbl(['Caso', 'Prob.', 'Ventas FY28e', 'Margen op.', 'UPA', 'P/U', 'Precio', 'Retorno', 'Supuestos'], scen_rows)}
<p class="note">Precio esperado ponderado: {usd(ep, 1)} ({pc(er, 1, True)}). Supuestos comunes: impuesto 17–17.5% (tasa efectiva FY26: {FN['tax_rate']}%), acciones diluidas 14.20–14.30 mil m, otros ingresos US$0.5–1.5 mil M. Sin ventaja informativa sobre el consenso de ventas: mi base replica el consenso FY28 (571,340) con margen algo menor.</p>
<!--b:concentracion_region--><h2>Concentración por región, FY2026 (US$ m)</h2>{tbl(['Región', 'Ventas', 'Var.', '% ventas', 'Util. op.*', 'Margen*'], geo_rows)}<p class="note">*Utilidad operativa por segmento antes de I+D y administración corporativos (US$54.4 mil M); 212,468 − 54,405 = 158,063.</p>'''

# ================================================================== PAGINA 8
score_rows = [[a, b_, f'{c}/{d}'] for a, b_, c, d in SCORE['items']]
sma50, sma200 = TECH['sma50'], TECH['sma200']; ser = TECH['series']; wk = PORT['weights']
def zrow(label, key, cond):
    z = ZN[key]; return [label, f"US${z['price']:,.0f} ({z['vs_now']:+.0f}%)", f"{z['pe_ttm']}x / {z['pe_fy27c']}x", f"{z['base_ret']:+.0f}% / {z['exp_ret']:+.0f}%", f"{z['bear_ret']:+.0f}% / {z['bull_ret']:+.0f}%", cond]
zones_rows = [['Hoy (no comprar)', f"{usd(P, 2)}", f"{ZN['ahora']['pe_ttm']}x / {ZN['ahora']['pe_fy27c']}x", f"{ZN['ahora']['base_ret']:+.0f}% / {ZN['ahora']['exp_ret']:+.0f}%", f"{ZN['ahora']['bear_ret']:+.0f}% / {ZN['ahora']['bull_ret']:+.0f}%", 'Esperar; no perseguir el precio'],
              zrow('Tramo A', 'A', 'Tesis intacta; retorno esperado ≈ +9%'), zrow('Tramo B', 'B', 'Tesis intacta y múltiplo ≤ 28x FY27e'), zrow('Tramo C', 'C', 'Cerca del mínimo de 52 sem. (US$246.63); revisar tesis antes')]
tr = ENT['tranches_pct']; trd = ENT['tranches_usd']
filtro_rows = [['Liderazgo', '<b>Cumple</b>', f"iPhone {iph_share:.0f}% de ventas; base instalada activa en máximo histórico; ventas FY26 +15.1%, Servicios +13%"],
 ['Márgenes', '<b>Cumple</b>', f"Margen operativo {FYd['FY2026']['oi']/FYd['FY2026']['rev']*100:.1f}% (FY25 {FYd['FY2025']['oi']/FYd['FY2025']['rev']*100:.1f}%); margen bruto {FYd['FY2026']['gp']/FYd['FY2026']['rev']*100:.1f}%"],
 ['Balance', '<b>Cumple</b>', f"Caja neta US${BS['net_cash']/1000:.1f} mil M; deuda/EBITDA {FN['debt_ebitda']:.2f}x; flujo libre US${FYd['FY2026']['fcf']/1000:.1f} mil M"],
 ['Valuación', '<b>No cumple</b>', f"P/U {pe_ttm}x (mediana 10 años {med_pe}x); PEG {FN['peg']:.2f}; rendimiento de flujo libre {FN['fcf_yield_pct']:.2f}%; potencial a PO {pc(potential, 1, True)}"],
 ['Gobierno', '<b>Cumple, con vigilancia</b>', 'EY: opinión limpia y control interno efectivo; transición de CEO desde 2026-09-01; sin compras de insiders']]
p8 = f'''<div class="twocol p8cols"><div><!--b:historia_vboveda--><h2>Historia en Vboveda</h2><p><b>Sin posición actual.</b> Apple aparece solo en un corte de febrero de 2026 (0.228 títulos a US$253.69) y como meta de entrada (~US$244 o ~US$270) en «Metas del portafolio»; no existe ficha de empresa. Hoy el portafolio tiene seis acciones (MELI, MSFT, UBER, NFLX, GOOG, ZETA) y un límite de siete. <b>No registro ninguna compra ni venta como ejecutada.</b></p>
<!--b:filtro--><h2>Filtro inicial</h2>{tbl(['Criterio', 'Resultado', 'Evidencia'], filtro_rows)}<p class="note">Pasa 4 de 5: calidad sí, valuación no. Un solo criterio en contra basta para esperar, pero no para descartar la empresa.</p>
<!--b:conviction_score--><h2>Conviction Score</h2>{tbl(['Criterio', 'Evidencia', 'Puntos'], score_rows)}<p><b>Total {SCORE['total']}/100.</b> La calidad (80/80) es máxima; el descuento (0/20) es nulo: PEG {FN['peg']:.2f} y el precio supera el objetivo del consenso. El score ordena evidencia, <b>no es probabilidad ni sustituye el juicio</b>.</p>
<!--b:tecnico--><h2>Técnico</h2><p>Precio {usd(P, 2)} vs. SMA50 US${sma50:,.2f} ({TECH['price_vs_sma50_pct']:+.1f}%) y SMA200 US${sma200:,.2f} ({TECH['price_vs_sma200_pct']:+.1f}%; pendiente 20 sesiones {TECH['sma200_slope_20d_pct']:+.1f}%), RSI14 {TECH['rsi14']}. Tendencia alcista y sin sobrecompra, a {abs(TECH['drawdown_from_hi_pct']):.1f}% del máximo de cierre. El técnico <b>no es la razón</b> de esperar: es el precio frente a la UPA.</p>
<div class="chartbox"><b>Precio con SMA50 y SMA200 (US$) — 130 sesiones</b>{price_chart(ser['dates'], ser['price'], bands=[('SMA50', ser['sma50'], CORAL), ('SMA200', ser['sma200'], TEAL)], w=270, h=120, ymin=250, ymax=370)}<small>Naranja SMA50; verde SMA200. Fuente: Yahoo Chart.</small></div>
<!--b:sesgos--><h2>Sesgos y confianza</h2>{ul(['<b>Anclaje a mi meta anterior (US$244–270):</b> no es valor, es un número; las zonas de abajo salen de UPA × múltiplo.', '<b>Marca conocida:</b> usar el producto no cambia el P/U; la familiaridad inflaba mi confianza en NVDA y aquí también.', '<b>FOMO:</b> la acción sube 27% en un año; esperar tiene costo si no baja. Confianza: <b>media</b> (escenarios sin modelo completo).'])}</div>
<div><!--b:mapa_entrada--><h2>Mapa de precios de entrada</h2>{tbl(['Zona', 'Precio', 'P/U UDM / FY27e', 'Base / esperado', 'Bajista / alcista', 'Condición'], zones_rows)}<p class="note">Retornos a 12 meses contra mis precios de escenario (PO base {usd(M['po'])}; esperado {usd(ep, 0)}; bajista {usd(items[0]['price'])}; alcista {usd(items[2]['price'])}). No son órdenes ni stops: un precio menor mejora el retorno pero no garantiza la tesis.</p>
<!--b:grafica_zonas--><div class="chartbox"><b>Zonas de entrada frente a mis escenarios (US$)</b>{zone_chart(h=205)}<small>Franjas = tramos A, B y C; líneas = precio de hoy y escenarios de 12 meses.</small></div>
<!--b:posicion_maxima--><h2>Posición máxima y plan por tramos (no ejecutado)</h2><p><b>Máximo {ENT['max_pct']:.0f}% de la cuenta</b> (≈US${ENT['max_usd']:,.0f} sobre US${w_acc:,.0f}: US$5,537 hoy + US$505 del 2026-12-30), repartido en tres tramos: A {tr['A']}% (≈US${trd['A']:,.0f}), B {tr['B']}% (≈US${trd['B']:,.0f}), C {tr['C']}% (≈US${trd['C']:,.0f}). Por qué 8%: calidad 80/100 y beta 0.99 con correlación diaria de {M['corr']['MSFT']:.2f} con MSFT y {M['corr']['GOOGL']:.2f} con GOOGL (diversifica el ciclo de IA), pero sin descuento y con litigios abiertos. Revisar si el peso supera 12% por apreciación.</p>
<!--b:encaje_cartera--><h2>Encaje en la cartera</h2><p>Pesos (corte 2026-12-04): {', '.join(f'{k} {v:.1f}%' for k, v in wk.items())}. El efectivo de US$249 está reservado a NVDA; Apple solo entraría con capital nuevo (depósito del 12-30) si el precio llega a una zona. <b>Límite de siete acciones:</b> con NVDA ya serían siete; entrar a Apple exigiría reemplazar una posición (la más débil por tesis, no por tamaño); esa decisión es tuya y no la propongo ahora.</p>
<!--b:salida_total_parcial--><h2>Salida</h2><p><b>Total:</b> desaceleración que rompa el caso base (ventas &lt; +5% dos trimestres; Servicios &lt; +10%), manipulación contable futura, salida del CEO o del CFO sin sucesión clara, orden regulatoria que reduzca el margen de Servicios por debajo de 72%. <b>Parcial:</b> recortar si el peso supera 12% o si el P/U vuelve a 40x sin UPA que lo respalde.</p>
<!--b:decision--><div class="verdict"><b>Decisión: ESPERAR.</b> No comprar a {usd(P, 2)}. Primer tramo en US${ZN['A']['price']:.0f} (−{abs(ZN['A']['vs_now']):.0f}%); revisar tras resultados de fines de enero.</div></div></div>'''

# ================================================================== PAGINA 9
src_rows = [['10-K FY2026', '2026-11-03', 'Estados anuales, segmentos, legal, recompras, controles (EY)', 'aapl-20260926.htm · 0000320193-26-000026'], ['8-K Item 2.02 (resultados T4)', '2026-11-02', 'Trimestre, categorías, regiones, balance, flujo', 'a8-kex991q4202609262026.htm · 0000320193-26-000024'],
            ['8-K Items 8.01/9.01 (bonos)', '2026-11-09', 'Emisión de US$7.5 mil M', '0001140361-26-042798'], ['8-K Item 5.02 (CEO)', '2026-04-20', 'Ternus CEO desde 2026-09-01; Cook presidente ejecutivo', '0001140361-26-015711'],
            ['8-K Item 5.02 (contador principal)', '2026-01-02', 'Ben Borders sucede a Chris Kondo', '0001140361-26-000199'], ['DEF 14A', '2026-01-08', 'Accionistas &gt; 5% y directivos', '0001308179-26-000008'],
            ['Schedule 13G / 13G/A', '2026-03-26, 2026-04-29', 'Vanguard (0%) y Vanguard Capital Management (7.48%)', '0000102909-26-000630, 0002100119-26-000139'], ['13F-HR Berkshire Hathaway', '2026-11-16', f"Tenencia AAPL al 2026-09-30 ({BRK['aapl_shares']:,} acciones)", BRK['accession']],
            ['Forms 4', '2026-06-01 a 2026-12-09', f'{len(INS)} transacciones; {len(sales)} ventas, 0 compras', 'data/insiders.json'], ['SEC companyfacts', '2026-12-09', 'AAPL, MSFT, GOOGL, AMZN (UPA, flujo, balance)', 'data/*_facts.json'],
            ['Yahoo Chart (AAPL, MSFT, GOOGL, AMZN, SPY, QQQ)', '2026-12-09', 'Precios diarios 10 años', 'query1.finance.yahoo.com/v8/finance/chart'], ['S&amp;P Global vía StockAnalysis', '2026-12-09', 'Consenso: 44 analistas, objetivo US$349.41', 'stockanalysis.com/stocks/aapl/forecast/'],
            ['Notas de Vboveda', '2026-02 a 2026-12-04', 'Portafolio, metas, límite de siete acciones', 'Portafolio de Inversion']]
div_rows = [
 ['Recompras FY26', '10-K, capital: US$85.8 mil M', '8-K, flujo de efectivo: US$86.4 mil M', 'Diferencia de US$0.6 mil M por base de reconocimiento; el puente de flujo usa el estado de flujos (caja)'],
 ['Obligaciones de compra', '10-K, liquidez: otras US$27.3 mil M', '10-K, nota 13: incondicionales a más de un año US$24.8 mil M', 'Alcance distinto; la página 2 usa US$27.3 mil M (con US$9.9 mil M a 12 meses)'],
 ['UPA base de comparación', 'FY26 GAAP US$8.98 (incluye ≈US$0.05 de reembolsos solo en T4)', 'Consenso FY27e US$9.42 (no-GAAP)', 'El +4.9% no es comparable punto a punto; reembolsos del año completo: sin dato'],
 ['P/U de hoy vs. serie histórica', '39.2x con US$352.27 (2026-12-09)', f"{H['pe_apple_same'][-1]}x con precio del 2026-11-10 (última de la serie)", 'Misma UPA GAAP; solo cambia la fecha del precio. Ambos son el máximo de diez cierres'],
 ['Acciones', '14,532.182 m (portada 10-K, 2026-10-23)', '14,532.259 m (balance, 2026-09-26); diluidas promedio 14,720.3 m', 'Capitalización con acciones en circulación; UPA con diluidas promedio'],
 ['Tenencia de Vanguard', 'Proxy: 1,415.8 m (9.63%, dato jun-2025)', '13G de 2026: 0% y Vanguard Capital Management 7.48%', 'Reorganización de Vanguard; no se suman ambas cifras']]
p9 = f'''<!--b:metodologia--><h2>Metodología aplicada</h2>{ul([
'Método vigente de análisis de acciones (Vboveda): historia en la bóveda, SEC como fuente primaria, score de 100 puntos, valoración con dos métodos, catalizadores, riesgos, pre-mortem y mapa de precios; plantilla GBM v2.3 de nueve páginas con matriz de bloques obligatorios, adaptada a una compra futura.',
'Cifras de resultados: 8-K EX-99.1 del 2026-11-02 y 10-K del 2026-11-03. UDM = FY2026 (Apple cierra en septiembre; el T1 FY27 aún no se reporta).',
'Escenarios a 12 meses: precio de diciembre 2027 = UPA FY2028e × múltiplo; FY2028e = ventas × margen operativo + otros ingresos, menos impuesto, ÷ acciones diluidas. Probabilidades de juicio propio, no calibradas.',
'Mapa de entrada: precios A/B/C elegidos para que el retorno esperado ponderado a 12 meses sea ≈+9%, +17% y +27% con los mismos escenarios; el precio no se ajusta por tendencia técnica. ROIC = utilidad operativa × (1 − tasa efectiva 17.0%) ÷ (patrimonio + deuda): con recompras masivas el patrimonio es bajo y el ROE/ROIC se inflan; se usa solo para el umbral del score.',
'P/U histórico: precio al fin de cada ejercicio ÷ UPA diluida GAAP; pares en los 45 días posteriores al cierre de cada ejercicio de Apple. Técnico: SMA50/SMA200 y RSI14 (Wilder) con cierres hasta 2026-12-09. Beta y correlación: 504 retornos diarios.',
'Controles numéricos en el código (aserciones): ventas por categoría y por región = ventas totales (478,834); puente de caja cuadra con el cambio en efectivo (+371); flujo libre = flujo operativo − CAPEX en FY22–FY26; probabilidades = 100% y PO = UPA × múltiplo (313 = 10.42 × 30); capitalización = precio × acciones.'])}
<!--b:fuentes--><h2>Fuentes y fecha de corte (2026-12-09)</h2>{tbl(['Fuente', 'Fecha', 'Usado para', 'Dónde'], src_rows)}
<!--b:divergencias--><h2>Divergencias y limitaciones</h2>{tbl(['Tema', 'Dato A', 'Dato B', 'Tratamiento'], div_rows)}{ul([
'<b>Consenso FY27e/FY28e:</b> UPA no-GAAP de S&amp;P Global; ingresos de FY28 y FY27 provienen de la misma página; sin acceso a estimados por trimestre (T1 FY27).',
'<b>Sin dato:</b> cuota de mercado de smartphones, pagos de Google a Apple (no revelados), estimados forward de pares, calendario oficial del T1 FY27, comisiones/spread/tipo de cambio en GBM, efecto anual de los reembolsos de aranceles.',
'<b>Legal:</b> el 10-K no cuantifica pérdidas por DOJ, DMA ni Epic; los escenarios bajistas lo reflejan solo con menor margen y múltiplo.',
'<b>Portafolio:</b> pesos del corte 2026-12-04 informados por el usuario; cuenta de US$5,537 con US$249 de efectivo y depósito de US$505 el 2026-12-30 informados en conversación, no verificados en GBM.'])}
<h2>Control de calidad: matriz de bloques obligatorios (plantilla v2.3)</h2>@@MATRIZ@@
<!--b:declaraciones_finales--><div class="callout"><b>Vboveda Research</b> — Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.<br>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. <b>No soy asesor financiero; la decisión es tuya.</b></div>'''

# ---------------------------------------------------------------- matriz de bloques obligatorios (plantilla v2.3)
import sys; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'gbm_v22'))
import verificar_matriz as VM, gbm_blocks as GB
_blocks = VM.blocks_from_bodies({1: p1, 2: p2, 3: p3, 4: p4, 5: p5, 6: p6, 7: p7, 8: p8, 9: p9})
TITLES_ = {k: v[0] for k, v in GB.TITLES.items()}
_miss, _nas = GB.check(_blocks); assert not _miss, f'Bloques faltantes: {_miss}'
_mtxt = ''.join(f"<b>Pág. {_p} ({TITLES_[_p]}) — {len(_names) - sum(1 for q, _ in _nas if q == _p)}/{len(_names)}:</b> " + ' · '.join(('n/a ' if (_p, b) in _nas else '✓ ') + b.replace('_', ' ') for b in _names) + '<br>' for _p, _names in GB.MATRIX.items())
p9 = p9.replace('@@MATRIZ@@', f'<p class="note">{_mtxt}Total: {sum(len(v) for v in GB.MATRIX.values())} bloques obligatorios, {sum(len(v) for v in GB.MATRIX.values()) - len(_nas)} presentes, {len(_nas)} n/a, 0 faltantes (gbm_blocks.check; detalle en verificar_matriz.py).</p>')

pages = [page(1, 'Apple Inc. (AAPL)', p1, 'Perspectiva NEUTRAL: negocio excelente, precio exigente; ESPERAR entrada por debajo de US$285', 'Portada y tesis'),
         page(2, 'Ventajas, barreras y flujo libre', p2, 'Ecosistema + Servicios de margen alto; el flujo libre financia recompras, pero los compromisos crecen', 'Ventajas y economía'),
         page(3, 'Valuación', p3, f'PO 12m base {usd(M["po"])}: UPA FY2028e {usd(M["po_eps"], 2)} × {M["po_mult"]}x', 'Valuación'),
         page(4, 'Información financiera', p4, '', 'Datos de la acción y estados'), page(5, 'Consenso, precio y alcance', p5, '', 'Consenso y declaraciones'),
         page(6, 'Negocio y salud financiera', p6, '', 'Extensión Vboveda'), page(7, 'Macro, riesgos y escenarios', p7, '', 'Extensión Vboveda'),
         page(8, 'Análisis personal y decisión', p8, f'Acción: ESPERAR · tramos A/B/C en US${ZN["A"]["price"]:.0f}/{ZN["B"]["price"]:.0f}/{ZN["C"]["price"]:.0f} · máximo {ENT["max_pct"]:.0f}% · no ejecutado', 'Extensión Vboveda'),
         page(9, 'Metodología, fuentes y declaraciones', p9, '', 'Extensión Vboveda')]
css += '.p5 .contact{padding:5pt 8pt;margin:3pt 0}.p4cols{grid-template-columns:1fr 1.2fr;gap:9pt}.p9 .twocol{align-items:start}'
doc = '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Apple (AAPL) — Reporte tipo GBM 2026-12-09</title><style>' + css + '</style></head><body>' + ''.join(pages) + '</body></html>'
out = OUT / 'AAPL_gbm_2026-12-09.html'; out.write_text(doc, encoding='utf-8'); print(out, len(doc), 'paginas', len(pages))
