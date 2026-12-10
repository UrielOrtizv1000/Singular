# -*- coding: utf-8 -*-
"""Genera el reporte NVDA gbm (9 paginas carta) desde data/nvda_input.json. Ejecutar: python model_nvda.py && python build_nvda.py
Salida: render/NVDA_gbm_2026-12-09.html (autocontenido). El PDF se imprime con Chrome headless (ver print_pdf.ps1/README en la nota de control)."""
import base64, html, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / 'data' / 'nvda_input.json', encoding='utf-8'))
OUT = HERE / 'render'; OUT.mkdir(exist_ok=True)
FONT = base64.b64encode((HERE.parent / 'data' / 'plex-400.woff2').read_bytes()).decode()
M, FN, H, SC, SCORE, PORT, TECH, META = D['market'], D['financials'], D['history'], D['scenarios'], D['score'], D['portfolio'], D['technical'], D['meta']
CONS = M['consensus']; P = M['price']
TEAL, BLUE, TURQ, CORAL, RED, NAVY, SAGE, LAV, GREY, PALE = '#006A7C', '#3E5DA8', '#2AB09E', '#E07C44', '#A43A43', '#1A2740', '#6F927D', '#B5B9DF', '#E3E3E3', '#F4F6F8'

def e(x): return html.escape(str(x))
def n0(v): return f'{v:,.0f}'
def n1(v): return f'{v:,.1f}'
def usd(v, d=0): return 'US$' + v if isinstance(v, str) else f'US${v:,.{d}f}'
def bn(v_m, d=1): return f'{v_m/1000:,.{d}f}'
def pc(v, d=1, sign=False): return f'{v:+.{d}f}%' if sign else f'{v:.{d}f}%'
def ul(items, cls=''): return f'<ul class="{cls}">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
def tbl(head, rows, cls='', hl_row=None):
    th = ''.join(f'<th>{h}</th>' for h in head)
    trs = ''
    for i, r in enumerate(rows):
        trs += '<tr' + (' class="hlrow"' if hl_row == i else '') + '>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

# ------------------------------------------------------------------ numeros base y comprobaciones
FY, T, F9, F9p, Q = FN['FY'], FN['TTM'], FN['F9_27'], FN['F9_26'], FN['Q']
SH = M['shares_m']
assert abs(M['market_cap_m'] - P * SH) < 1
assert abs(M['po'] - M['po_eps'] * M['po_mult']) < 1
assert abs(M['po_potential_pct'] - (M['po'] / P - 1) * 100) < .06
items = SC['items']
assert sum(s['prob'] for s in items) == 100
assert abs(sum(s['prob'] * s['price'] for s in items) / 100 - SC['expected_price']) < .06
assert all(abs(s['price'] - s['eps'] * s['multiple']) < 1 for s in items)
plat = [('Hyperscale', 60.1, 71), ('AI Clouds, Industrial y Enterprise', 47.5, 195), ('Edge Computing', 8.2, 42)]   # CFO commentary T3 FY27 (US$ miles de millones, crec. a/a %)
assert abs(sum(x[1] for x in plat) - Q['Q3FY27']['rev'] / 1000) < .15
geo = [('Estados Unidos', 72899), ('Taiwán', 30295), ('China (incl. Hong Kong)', 11050), ('Otros', 1600)]  # 10-Q T3 FY27
assert sum(g[1] for g in geo) == Q['Q3FY27']['rev']
cum_fcf = sum(FY[k]['fcf'] for k in ['FY2023', 'FY2024', 'FY2025', 'FY2026']) + FN['FCF_company']['9M27']
assert cum_fcf == sum(FY[k]['fcf'] for k in FY) + FN['FCF_company']['9M27']
RT = SH   # acciones (m)
INS = json.load(open(HERE / 'data' / 'insiders.json', encoding='utf-8'))
def ins_summary():
    g = {}
    for x in INS:
        if x.get('code') != 'S': continue
        k = (x['owner'], x['role'], x['tenb5_1']); a = g.setdefault(k, dict(sh=0, val=0, d0='9999', d1='0000'))
        a['sh'] += x['shares']; a['val'] += x['shares'] * x['price']; a['d0'] = min(a['d0'], x['date']); a['d1'] = max(a['d1'], x['date'])
    rows = []
    for (o, r, t), a in sorted(g.items(), key=lambda z: -z[1]['val']):
        nm = o.title() if o.isupper() else o
        role = {'isDirector': 'Director'}.get(r.split()[0], 'Funcionario') if r.startswith('is') else r
        rows.append([nm, 'Director' if 'isDirector' in r else r.replace('isOfficer', '').strip(), f"{a['d0']} a {a['d1']}", n0(a['sh']), usd(a['val'] / a['sh'], 2), f"{a['val']/1e6:,.1f}", 'Sí' if t else 'No indicado'])
    return rows
INS_ROWS = ins_summary()
INS_BUYS = sum(1 for x in INS if x.get('code') == 'P')
assert INS_BUYS == 0

# ------------------------------------------------------------------ SVG
def txt(x, y, s, size=6.5, weight=400, fill='#222', anchor='start', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

def donut(segs, centre, sub, w=270, h=118, colors=None):
    colors = colors or [BLUE, TURQ, CORAL, NAVY, SAGE]
    cx, cy, ro, ri = 62, 59, 50, 30; tot = sum(v for _, v in segs); a = 0; paths = ''
    for i, (nm, v) in enumerate(segs):
        sp = 2 * math.pi * v / tot
        x0, y0 = cx + ro * math.sin(a), cy - ro * math.cos(a); x1, y1 = cx + ro * math.sin(a + sp), cy - ro * math.cos(a + sp)
        x2, y2 = cx + ri * math.sin(a + sp), cy - ri * math.cos(a + sp); x3, y3 = cx + ri * math.sin(a), cy - ri * math.cos(a); lg = 1 if sp > math.pi else 0
        paths += f'<path d="M{x0:.2f},{y0:.2f} A{ro},{ro} 0 {lg} 1 {x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f} A{ri},{ri} 0 {lg} 0 {x3:.2f},{y3:.2f} Z" fill="{colors[i % len(colors)]}" stroke="#fff" stroke-width=".8"/>'
        a += sp
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">{paths}' + txt(cx, cy - 1, centre, 9, 700, '#111', 'middle') + txt(cx, cy + 9, sub, 5.6, 400, '#444', 'middle')
    for i, (nm, v) in enumerate(segs):
        y = 20 + i * 24
        s += f'<rect x="126" y="{y-6}" width="9" height="6" rx="1.5" fill="{colors[i % len(colors)]}"/>' + txt(139, y, e(nm), 6.4, 400) + txt(139, y + 8.5, f'{v/tot*100:.1f}%  ·  {v:,.0f}'.replace(',', ','), 6.2, 700, '#111')
    return s + '</svg>'

def hbars(rows, w=270, h=70, unit='%', color=BLUE, maxv=None, label_w=112, dec=0):
    maxv = maxv or max(v for _, v in rows); bh = 8; gap = 6; s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; y = 6
    for nm, v in rows:
        bw = (w - label_w - 40) * v / maxv
        s += txt(0, y + 6.5, e(nm), 6.3) + f'<rect x="{label_w}" y="{y}" width="{bw:.1f}" height="{bh}" fill="{color}"/>' + txt(label_w + bw + 3, y + 6.8, f'{v:.{dec}f}{unit}', 6.3, 700)
        y += bh + gap
    return s + '</svg>'

def combo_fcf(cats, rev, fcf, capex_ratio, w=270, h=150):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 22, h - 22, 8, w - 8; ymax = max(rev) * 1.08; n = len(cats); step = (right - left) / n; bw = step * .5
    Y = lambda v: bot - v / ymax * (bot - top)
    pts = []
    for i, c in enumerate(cats):
        cx = left + step * i + step / 2
        s += f'<rect x="{cx-bw/2:.1f}" y="{Y(rev[i]):.1f}" width="{bw:.1f}" height="{bot-Y(rev[i]):.1f}" fill="{BLUE}"/>' + txt(cx, Y(rev[i]) - 3, f'{rev[i]/1000:,.0f}', 6, 700, '#111', 'middle')
        s += f'<rect x="{cx-12:.1f}" y="3" width="24" height="11" rx="2.5" fill="{GREY}"/>' + txt(cx, 11.2, f'{capex_ratio[i]:.1f}%', 6, 400, '#111', 'middle') + txt(cx, bot + 9, c, 6, 400, '#444', 'middle')
        pts.append((cx, Y(fcf[i])))
    s += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{TURQ}" stroke-width="1.8"/>'
    for (x, y), v in zip(pts, fcf): s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1" fill="#fff" stroke="{TURQ}" stroke-width="1.2"/>' + txt(x + 4, y + 8 if v < 60000 else y + 8.5, f'{v/1000:,.0f}', 6.2, 700, TEAL if v < 60000 else '#fff', 'start' if v < 60000 else 'middle')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

def stacked_cum(labels, vals, cap, w=270, h=150):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 18, h - 22, 8, w - 8; n = len(labels); step = (right - left) / n; bw = step * .56
    ymax = 14.0  # % del valor de mercado actual
    Y = lambda p: bot - p / ymax * (bot - top)
    cols = [LAV, SAGE, TEAL, BLUE, TURQ, CORAL]; cum = 0
    for i, (lb, v) in enumerate(zip(labels, vals)):
        cx = left + step * i + step / 2; p0 = cum / cap * 100; cum += v; p1 = cum / cap * 100
        s += f'<rect x="{cx-bw/2:.1f}" y="{Y(p1):.1f}" width="{bw:.1f}" height="{max(.8, Y(p0)-Y(p1)):.1f}" fill="{cols[i % 6]}"/>' + txt(cx, Y(p1) - 3, f'{p1:.1f}%', 6, 700, '#111', 'middle') + txt(cx, bot + 9, lb, 6, 400, '#444', 'middle')
    s += f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/>' + txt(right, top + 2, 'Valor de mercado actual = 100% (fuera de escala)', 5.6, 400, '#666', 'end')
    return s + '</svg>'

def multi_line(xs, series, ymax, w=340, h=150, ytick=20, hline=None, note=None):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 8, h - 26, 22, w - 6
    X = lambda i: left + (right - left) * i / (len(xs) - 1); Y = lambda v: bot - v / ymax * (bot - top)
    for t in range(0, int(ymax) + 1, ytick):
        s += f'<line x1="{left}" y1="{Y(t):.1f}" x2="{right}" y2="{Y(t):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(t) + 2, f'{t}x', 5.6, 400, '#555', 'end')
    for i, lb in enumerate(xs): s += txt(X(i), bot + 8, lb, 5.5, 400, '#555', 'middle', f'transform="rotate(-30 {X(i):.1f} {bot+8:.1f})"')
    if hline: s += f'<line x1="{left}" y1="{Y(hline):.1f}" x2="{right}" y2="{Y(hline):.1f}" stroke="#777" stroke-width=".7" stroke-dasharray="3 3"/>' + txt(right, Y(hline) - 2, f'Mediana NVDA {hline:.1f}x', 5.6, 400, '#555', 'end')
    for nm, vals, col, wd in series:
        seg = []
        for i, v in enumerate(vals):
            if v is None or v > ymax: seg.append(None)
            else: seg.append((X(i), Y(v)))
        cur = []
        for pt in seg + [None]:
            if pt is None:
                if len(cur) > 1: s += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in cur)}" fill="none" stroke="{col}" stroke-width="{wd}"/>'
                for x, y in cur: s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.4" fill="#fff" stroke="{col}" stroke-width=".9"/>'
                cur = []
            else: cur.append(pt)
    lx = left + 4
    for nm, vals, col, wd in series:
        s += f'<rect x="{lx}" y="{h-8}" width="9" height="2.4" fill="{col}"/>' + txt(lx + 12, h - 5.5, nm, 5.8, 400, '#333'); lx += 12 + len(nm) * 3.4 + 12
    return s + '</svg>'

def price_chart(dates, price, lines=(), w=540, h=150, ymin=None, ymax=None, marks=(), bands=None, yfmt='{:.0f}'):
    top, bot, left, right = 10, h - 18, 26, w - 6; ymin = ymin if ymin is not None else min(price) * .9; ymax = ymax if ymax is not None else max(max(price), *(v for _, v, _ in lines) if lines else 0) * 1.05
    X = lambda i: left + (right - left) * i / (len(price) - 1); Y = lambda v: bot - (v - ymin) / (ymax - ymin) * (bot - top)
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for k in range(5):
        v = ymin + (ymax - ymin) * k / 4; s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(v) + 2, yfmt.format(v), 5.6, 400, '#555', 'end')
    for i in range(0, len(dates), max(1, len(dates) // 8)): s += txt(X(i), bot + 9, dates[i][2:7], 5.5, 400, '#555', 'middle')
    for nm, v, col in lines:
        s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width=".9" stroke-dasharray="4 3"/>' + txt(left + 4, Y(v) - 2.5, nm, 5.8, 700, col, 'start')
    s += f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(price))}" fill="none" stroke="{BLUE}" stroke-width="1.3"/>'
    for nm, ser, col in (bands or []):
        pts = [(X(i), Y(v)) for i, v in enumerate(ser) if v is not None]
        s += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="1"/>'
    for d, lab, col in marks:
        if d in dates:
            i = dates.index(d); k = [m[0] for m in marks].index(d)
            s += f'<circle cx="{X(i):.1f}" cy="{Y(price[i]):.1f}" r="2.3" fill="{col}"/>' + txt(X(i) - 4, Y(price[i]) + [-6, 10, -16, 20][k % 4], lab, 5.6, 700, col, 'end')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

def rsi_chart(dates, vals, w=540, h=62):
    top, bot, left, right = 6, h - 14, 26, w - 6; X = lambda i: left + (right - left) * i / (len(vals) - 1); Y = lambda v: bot - v / 100 * (bot - top)
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for t in (30, 50, 70): s += f'<line x1="{left}" y1="{Y(t):.1f}" x2="{right}" y2="{Y(t):.1f}" stroke="{"#E07C44" if t != 50 else "#ddd"}" stroke-width=".5" stroke-dasharray="3 3"/>' + txt(left - 3, Y(t) + 2, str(t), 5.5, 400, '#555', 'end')
    s += f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))}" fill="none" stroke="{TEAL}" stroke-width="1.2"/>'
    return s + txt(right, bot + 9, f'RSI14 Wilder al {TECH["as_of"]}: {TECH["rsi14"]}', 5.8, 700, TEAL, 'end') + '</svg>'

def scen_bars(w=270, h=130):
    xs = [50, 135, 220]; base = h - 24; mx = max(s['price'] for s in items) * 1.15
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for x, sc in zip(xs, items):
        bh = (base - 28) * sc['price'] / mx; col = {'Bajista': RED, 'Base': BLUE, 'Alcista': TURQ}[sc['name']]
        s += f'<rect x="{x-20}" y="{base-bh:.1f}" width="40" height="{bh:.1f}" fill="{col}"/>' + txt(x, base - bh - 14, f'{usd(sc["price"])} · {sc["prob"]}%', 6.4, 700, '#111', 'middle') + txt(x, base - bh - 6, f'{sc["ret_pct"]:+.1f}%', 6.2, 400, '#333', 'middle') + txt(x, base + 9, sc['name'], 6.4, 700, '#111', 'middle') + txt(x, base + 17, f'UPA {sc["eps"]:.2f} × {sc["multiple"]}x', 5.5, 400, '#555', 'middle')
    py = base - (base - 28) * P / mx
    s += f'<line x1="8" y1="{py:.1f}" x2="{w-8}" y2="{py:.1f}" stroke="{TEAL}" stroke-width=".8" stroke-dasharray="4 3"/>' + txt(8, 8, f'Línea punteada = precio hoy {usd(P, 2)}', 5.8, 700, TEAL, 'start')
    return s + '</svg>'

def risk_matrix(risks, w=250, h=150):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg"><rect x="28" y="6" width="214" height="118" fill="{PALE}"/>'
    for j in range(6): s += f'<line x1="28" y1="{6+j*23.6:.1f}" x2="242" y2="{6+j*23.6:.1f}" stroke="#ccc" stroke-width=".4"/><line x1="{28+j*42.8:.1f}" y1="6" x2="{28+j*42.8:.1f}" y2="124" stroke="#ccc" stroke-width=".4"/>'
    for i, r in enumerate(risks):
        x = 28 + (r['p'] - .5) * 42.8; y = 124 - (r['i'] - .5) * 23.6; col = [TURQ, SAGE, CORAL, RED][min(3, (r['p'] * r['i']) // 7)]
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}" opacity=".92"/>' + txt(x, y + 2.4, str(i + 1), 7, 700, '#fff', 'middle')
    for k in range(1, 6): s += txt(28 + (k - .5) * 42.8, 133, str(k), 5.6, 400, '#555', 'middle') + txt(24, 124 - (k - .5) * 23.6 + 2, str(k), 5.6, 400, '#555', 'end')
    return s + txt(135, 146, 'Probabilidad (1–5) →', 5.8, 400, '#444', 'middle') + txt(6, 66, 'Impacto', 5.8, 400, '#444', 'middle', 'transform="rotate(-90 6 66)"') + '</svg>'

def spark_bars(vals, labels, color=BLUE, w=270, h=100, dec=1, div=1000, unit=''):
    top, bot, left, right = 14, h - 16, 6, w - 6; mx = max(vals) * 1.15; step = (right - left) / len(vals); bw = step * .55
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    for i, v in enumerate(vals):
        cx = left + step * i + step / 2; y = bot - v / mx * (bot - top)
        s += f'<rect x="{cx-bw/2:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bot-y:.1f}" fill="{color}"/>' + txt(cx, y - 3, f'{v/div:,.{dec}f}{unit}', 6, 700, '#111', 'middle') + txt(cx, bot + 9, labels[i], 5.8, 400, '#444', 'middle')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

# ------------------------------------------------------------------ plantilla de pagina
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

def page(n, title, body, subtitle='', section=''):
    sub = f'<div class="subtitle">{subtitle}</div>' if subtitle else '<div class="subtitle"></div>'
    return (f'<section class="page p{n}"><header><div><span class="date">{META["report_display"]}</span><span class="pill">Vboveda Research | Global Equities</span>'
            f'<span class="sect">{section}</span></div><div class="brandbox"><b class="brand">Vboveda<br>Research</b></div></header>'
            f'<h1>{title}</h1>{sub}<div class="content">{body}</div>'
            f'<footer><span>Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM. Uso personal y educativo; no es asesoramiento financiero.</span><b>| {n}</b></footer></section>')

# ================================================================== PAGINA 1
potential = M['po_potential_pct']
cap_bill = M['market_cap_m'] / 1e6
p1 = f'''<div class="kpis"><span><b>PO 12m (base propio):</b> {usd(M['po'])}</span><span><b>Potencial:</b> {pc(potential, 1, True)}</span><span><b>Capitalización:</b> US${cap_bill:.2f} billones</span><span><b>Precio:</b> {usd(P, 2)} (cierre 12-09)</span></div>
<div class="twocol p1cols"><div class="left"><p class="hero">Líder indiscutible en cómputo acelerado para IA, con un negocio que casi se duplicó otra vez, pero con una acción castigada por gobierno corporativo y control interno: el 10-Q presentado el 12-09 confirmó las cifras sin reexpresión; lo que queda abierto es la investigación y la reacción del mercado, que aún no se ve.</p>
<h2>¿Quién es NVIDIA?</h2><p>Diseña los chips (GPU), redes y sistemas de rack que entrenan y ejecutan modelos de IA, además del software que los hace funcionar (CUDA). Vende el hardware a nubes públicas (Hyperscale), a "neoclouds", empresas y gobiernos (AI Clouds, Industrial y Enterprise) y a consumidores y estaciones de trabajo (Edge Computing). Ejemplo concreto: una nube compra racks Vera Rubin NVL72 y renta capacidad a un laboratorio de IA; NVIDIA cobra por el sistema completo (chip, red, memoria y software), no por un componente suelto.</p>
<p>Resultados del tercer trimestre fiscal 2027 (terminado el 2026-10-25, 8-K del 2026-11-17 y 10-Q del 2026-12-09): ingresos {usd(bn(Q['Q3FY27']['rev']), 1)} mil millones (+103% a/a), margen bruto GAAP 74.8%, utilidad operativa {usd(bn(Q['Q3FY27']['oi']), 1)} mil millones (66.9% de margen) y flujo libre de {usd(bn(43777), 1)} mil millones. <b>El 10-Q se presentó el 2026-12-09 (21:41 UTC, tras el cierre) y confirma estas cifras sin cambios</b>: ingresos, utilidad operativa, utilidad neta y UPA coinciden con el comunicado.</p>
{donut([(n, v) for n, v, _ in plat], '115.8', 'US$ mil M · T3 FY27')}<p class="note">Ventas por plataforma, T3 FY27 (10-Q, nota 13; coincide con el CFO Commentary). Hyperscale +71% a/a; AI Clouds, Industrial y Enterprise +195%; Edge +42%.</p>
<h2>Clientes y geografías</h2><p>Tres clientes directos fueron 14%, 11% y 11% de las ventas del T3 FY27 (hace un año, cuatro con 22%, 15%, 13% y 11%); en nueve meses, cuatro clientes con 13%, 12%, 12% y 11%. Dos clientes directos son 18% y 17% de las cuentas por cobrar al 2026-10-25 (25%, 18% y 13% en enero). Las ventas se asignan por sede del cliente directo, no por destino de envío.</p>
{donut([(n, v) for n, v in geo], '115.8', 'US$ mil M · T3 FY27', colors=[BLUE, TURQ, CORAL, NAVY])}<p class="note">Geografía por sede del cliente directo, T3 FY27 (10-Q del 2026-12-09, nota de segmentos): Estados Unidos 62.9%, Taiwán 26.2%, China incl. Hong Kong 9.5%. Taiwán concentra a fabricantes/ensambladores (ODM).</p></div>
<aside class="panel"><h2 class="teal">Tesis de inversión</h2><ol>
<li><b>El motor sigue acelerando.</b> Ingresos UDM {usd(bn(T['rev']), 0)} mil M frente a {usd(bn(FY['FY2026']['rev']), 0)} mil M del ejercicio previo; guía del T4 de {usd(bn(FN['guide_q4']['rev']), 0)} mil M ±3% con 14 semanas; la empresa superó su propia guía en 4.6%, 5.7% y 7.3% en los últimos tres trimestres.</li>
<li><b>Economía excepcional y balance sano.</b> Margen operativo 66.9%, ROIC &gt; 65% bajo tres tratamientos del capital, deuda/EBITDA {FN['debt_ebitda']:.2f}x, flujo libre UDM {usd(bn(FN['fcf_ttm_company']), 0)} mil M y recompras de US$22 mil M en el trimestre.</li>
<li><b>Precio descuenta un riesgo real.</b> P/U UDM GAAP {FN['pe']['ttm_gaap']}x, {FN['pe']['fy27e_ng']}x sobre UPA no-GAAP del ejercicio 2027 (guía) y {FN['pe']['fy28e_own']}x sobre mi caso base 2028, contra una mediana propia de {H['pe_nvda_median_10y']}x en diez años. El mercado exige un descuento por gobierno, control interno y concentración de clientes financiados.</li></ol>
<h2 class="teal">Valuación</h2><p>PO 12m base = UPA FY2028e {usd(M['po_eps'], 2)} × {M['po_mult']}x = <b>{usd(M['po'])}</b> ({pc(potential, 1, True)}). Retorno esperado ponderado {pc(SC['expected_return_pct'], 1, True)} con probabilidades de juicio propio (30/50/20), no calibradas. El consenso (US${CONS['pt_mean']}) es anterior al 10-Q del 12-09 (las firmas aún no reaccionan) y exige ventas FY2028 de US$725.7 mil M; mi base supone US$560 mil M.</p>
<h2 class="teal">Cinco riesgos</h2><ul>
<li><b>Gobierno y control interno:</b> el 10-Q detalla debilidades materiales (tono de la dirección): sin reexpresión, pero el ICFR del 10-K «ya no debe usarse»; investigaciones de SEC/DOJ y demandas abiertas.</li>
<li><b>Exportaciones:</b> re-evaluación de envíos controlados a Taiwán; posible multa o restricción.</li>
<li><b>Financiación de clientes de IA:</b> garantías hasta US$105 mil M (OpenAI/SB Energy) y compromisos de suministro de US$390 mil M.</li>
<li><b>Ciclo y valuación:</b> capex de IA pausable; beta 2 años {M['beta_2y']:.2f}.</li>
<li><b>Ejecución y liderazgo:</b> rampa de Rubin, memoria escasa y transición de CEO (renuncia 11-11, reinstalado 11-22 con sueldo de US$1 y sin bono ni acciones nuevas hasta FY2028).</li></ul>
<div class="verdict"><b>Acción sugerida: compuerta del 10-Q cumplida; tramo A (1.5%) habilitado, no ejecutado.</b> Esperar la sesión del 12-10 (reacción al 10-Q, presentado tras el cierre) y abrir solo si precio ≤ US$135 y sin hallazgos nuevos (página 8).</div>
<h2 class="teal">Qué rompería la tesis (salida)</h2><ul>
<li><b>Desaceleración de la empresa:</b> crecimiento a/a por debajo de lo que sostiene el caso base (+32% en FY2028e), guía del T1 FY28 bajo el consenso o margen bruto &lt; 70%.</li>
<li><b>Manipulación contable futura:</b> reexpresión, nuevas debilidades materiales o renuncia/retiro de PwC (su opinión de ICFR del 10-K ya no debe usarse; el 10-Q no reexpresa estados).</li>
<li><b>Inestabilidad con el CEO:</b> otra salida o conflicto de J. Huang, o rotación de ejecutivos clave (ya hubo renuncia el 11-11, reinstalación el 11-22 y salida de A. Puri; la investigación sigue abierta).</li>
<li><b>Financiación de clientes de IA (agregado):</b> ejecución de garantías de NVIDIA o cuentas por cobrar &gt; 70 días de ventas (hoy ~64).</li></ul><h2 class="teal">Cronología de 30 días</h2>{tbl(['Fecha 2026', 'Hecho (fuente)', 'Cierre'], [
['11-08', 'Consejo abre investigación independiente (NT 10-Q)', usd(M['price_events']['2026-11-07'], 2) + ' *'],
['11-11', 'Renuncia de J. Huang; Kress CEO interina (8-K)', usd(M['price_events']['2026-11-11'], 2)],
['11-17', 'Resultados T3 FY27 y guía T4 (8-K)', usd(M['price_events']['2026-11-17'], 2)],
['11-23', 'Huang reinstalado (8-K 5.02)', usd(M['price_events']['2026-11-23'], 2)],
['12-04', 'NT 10-Q: retraso y debilidades materiales', usd(M['price_events']['2026-12-04'], 2)],
['12-07', '8-K 5.02: Huang a US$1 y sin bono; retenciones a ejecutivos', usd(M['price_events']['2026-12-08'], 2)],
['12-09', '10-Q T3 FY27 presentado (21:41 UTC, tras el cierre)', usd(M['price_events']['2026-12-09'], 2)]])}<small>*Cierre del 11-07, último día previo al anuncio (el 11-08 fue domingo). Cierres Yahoo Chart.</small></aside></div>'''

# ================================================================== PAGINA 2
cats = ['FY23', 'FY24', 'FY25', 'FY26', 'UDM T3']
rev_s = [FY['FY2023']['rev'], FY['FY2024']['rev'], FY['FY2025']['rev'], FY['FY2026']['rev'], T['rev']]
fcf_s = [FY['FY2023']['fcf'], FY['FY2024']['fcf'], FY['FY2025']['fcf'], FY['FY2026']['fcf'], FN['fcf_ttm_company']]
cap_s = [FY['FY2023']['capex'] / FY['FY2023']['rev'] * 100, FY['FY2024']['capex'] / FY['FY2024']['rev'] * 100, FY['FY2025']['capex'] / FY['FY2025']['rev'] * 100, FY['FY2026']['capex'] / FY['FY2026']['rev'] * 100, T['capex'] / T['rev'] * 100]
cum_labels = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26', '9M FY27']
fcf22 = 9108 - 976
cum_vals = [fcf22, FY['FY2023']['fcf'], FY['FY2024']['fcf'], FY['FY2025']['fcf'], FY['FY2026']['fcf'], FN['FCF_company']['9M27']]
cum_total = sum(cum_vals)
p2 = f'''<div class="twocol"><div><h2>Ventajas competitivas</h2>{ul([
'<b>Pila completa, no un chip:</b> GPU, CPU Vera, redes (NVLink, Spectrum-X), DPU, racks y software (CUDA, Nemotron) se venden y optimizan juntos; el cliente compra capacidad de cómputo por token, no un componente.',
'<b>Cadencia anual de arquitectura:</b> Blackwell Ultra y Vera Rubin NVL72 ya en envío (la rampa más rápida de la historia de la empresa, según el comunicado); los competidores deben alcanzar un objetivo móvil.',
'<b>Escala que asegura insumos:</b> compromisos de suministro por US$390 mil M (de US$279 mil M el trimestre previo), principalmente memoria multianual; costo de oportunidad alto para quien no tiene ese volumen.',
'<b>Rentabilidad que financia I+D:</b> I+D de US$7.5 mil M en el trimestre (+58% a/a) con margen operativo de 66.9%.'])}</div>
<div><h2>Dónde crece (sustituto de participación de mercado)</h2><p class="note">No hay una serie primaria de cuota de mercado de aceleradores verificable en filings; en su lugar se muestra el crecimiento a/a por plataforma, que sí es dato reportado.</p>{hbars([(n, g) for n, _, g in plat], unit='%', color=BLUE)}{hbars([('Centro de datos (% de ventas T3)', 107.6 / 115.844 * 100), ('Edge Computing (% de ventas T3)', 8.2 / 115.844 * 100)], unit='%', color=TURQ, dec=1, h=40)}</div></div>
<div class="full"><h2>Barreras de entrada</h2>{ul([
'<b>Ecosistema de software y desarrolladores:</b> CUDA y librerías aceleradas; el 10-Q del T2 FY27 reconoce que la exclusión del mercado de centros de datos de China ayuda a los competidores a construir ecosistemas propios, lo que confirma que el ecosistema es la barrera que se defiende.',
'<b>Capacidad de fabricación y memoria asegurada:</b> acuerdos multianuales con proveedores y socios de empaquetado (Amkor, SPIL, Unimicron y otros nombrados en el comunicado). Barrera real, pero también un pasivo: US$390 mil M no cancelables dependen de que la demanda se materialice.',
'<b>Escala financiera:</b> FCF UDM de US$148.7 mil M permite recomprar acciones (US$61.2 mil M en nueve meses), adquirir (Hugging Face, US$11.9 mil M) y garantizar a clientes; esa misma capacidad es lo que está generando exposición de crédito (garantías de hasta US$105 mil M).'], '')}
<h2>Evolución del flujo libre de efectivo</h2><p>FCF = flujo operativo − compras de propiedad, equipo e intangibles (− pagos de principal en los comunicados). Ventas y FCF en miles de millones de dólares; la etiqueta gris es CAPEX/ventas. <b>El FCF UDM de 148.7 mil M creció pese a un salto de cuentas por cobrar</b> (de US$38.5 mil M en enero a US$81.0 mil M en octubre, equivalente a ~64 días de ventas contra ~51 en enero, cálculo propio), por lo que parte de las ventas aún no se ha cobrado.</p>
<div class="twocol"><div class="chartbox"><b>Ventas (barras) y FCF (línea) — US$ miles de millones</b>{combo_fcf(cats, rev_s, fcf_s, cap_s)}<small>FY = ejercicio fiscal cerrado en enero; UDM al 2026-10-25 = FY26 − 9M FY26 + 9M FY27 (derivado). Fuente: 10-K y 8-K de SEC.</small></div>
<div class="chartbox"><b>FCF acumulado como % de la capitalización actual</b>{stacked_cum(cum_labels, cum_vals, M['market_cap_m'])}<small>Acumulado FY22–9M FY27: US${cum_total/1000:,.1f} mil M = {cum_total/M['market_cap_m']*100:.1f}% de US${M['market_cap_m']/1e6:.2f} billones. Segmentos = FCF anual (CFO − capex).</small></div></div>
<h2>Compromisos y exposición fuera de balance (US$ mil M)</h2>{tbl(['Concepto', 'T2 FY27 (jul-26)', 'T3 FY27 (oct-26)', 'Qué implica'], [
['Compromisos de suministro y capacidad', '279', '390', 'Memoria y capacidad multianuales; no cancelables: riesgo si la demanda cae'],
['Nube y arrendamientos de centros de datos', '74', '102', 'Arrendamientos de hasta 20 años aún sin iniciar; pueden cederse a terceros'],
['Garantías land/power/shell — SB Energy (OpenAI)', 'hasta 105 (ago-26)', 'hasta 105', 'Se activan por fases desde FY2029; ningún pago hasta hoy'],
['Garantías land/power/shell — neoclouds', 'sin dato', '3.5', 'Respaldo de crédito a socios; exposición bruta máxima'],
['Respaldos de crédito de potencia y sistemas', 'sin dato', '9.5', 'Exposición bruta máxima'],
['Compromisos con neoclouds (nube comprada a clientes)', '36', 'sin dato', 'Contingentes a que el cliente obtenga financiación; plazos ~6 años'],
['Compras de equity en clientes/ecosistema (no negociables)', 'sin dato', '65.5 (balance)', 'Inversiones en acciones privadas no líquidas; marcas a valor razonable']])}
<p class="note">Fuente: CFO Commentary del 2026-11-17 y 10-Q T2 FY27; el 10-Q T3 FY27 confirma suministro de US$390 mil M, garantías por US$118.0 mil M en total y US$712 m en escrow de socios. Los importes son máximos o bruto, no pasivos reconocidos. Se suman al riesgo de concentración: parte de la demanda financiada por NVIDIA vuelve a NVIDIA como ingreso (riesgo de circularidad que el mercado precia).</p></div>'''

# ================================================================== PAGINA 3
cal = H['fy_ends']; xs = [f'FY{x[2:4]}' if int(x[5:7]) < 3 else x[:7] for x in cal]
xs = [f"FY{str(int(x[:4]))[2:]}" for x in cal]
series = [('NVDA', H['pe_nvda'] + [FN['pe']['ttm_gaap']], BLUE, 1.9), ('AVGO', H['pe_peers']['AVGO'] + [H['peers_now']['AVGO']['pe']], TURQ, 1.1), ('MSFT', H['pe_peers']['MSFT'] + [H['peers_now']['MSFT']['pe']], CORAL, 1.1), ('AMD', H['pe_peers']['AMD'] + [H['peers_now']['AMD']['pe']], SAGE, 1.1)]
xs2 = xs + ['Hoy']
mult_grid = [10, 12, 14, 16, 18, 20]
eps_cols = [('FY2027e (guía)', FN['FY27e']['eps_ng']), ('FY2028e base propio', M['po_eps']), ('FY2028e consenso', CONS['fy28_eps_ng'])]
rows = []
for m in mult_grid:
    r = [f'<b>{m}x</b>']
    for nm, ev_ in eps_cols:
        v = ev_ * m; base = (m == M['po_mult'] and abs(ev_ - M['po_eps']) < 1e-9)
        r.append(f'<span class="{"hl" if base else ""}">{usd(v)}</span>')
    rows.append(r)
comp_rows = [['NVDA (GAAP UDM)', f"{FN['pe']['ttm_gaap']}x", f"{FN['pe']['fy27e_ng']}x", f"{FN['pe']['fy28e_cons']}x"],
             ['Broadcom (AVGO)', f"{H['peers_now']['AVGO']['pe']}x", 'sin dato', 'sin dato'], ['Microsoft (MSFT)', f"{H['peers_now']['MSFT']['pe']}x", 'sin dato', 'sin dato'], ['AMD', f"{H['peers_now']['AMD']['pe']}x", 'sin dato', 'sin dato']]
p3 = f'''<div class="callout"><b>Precio objetivo a 12 meses (caso base propio): {usd(M['po'])}.</b> UPA sostenible FY2028e {usd(M['po_eps'], 2)} × múltiplo {M['po_mult']}x = {usd(M['po'])}; potencial {pc(potential, 1, True)} desde {usd(P, 2)}. Es un valor <b>condicionado</b>: el 10-Q ya confirmó las cifras, pero la investigación (SEC, DOJ, Comercio) y las licencias de exportación siguen abiertas.</div>
<h2>¿Qué descuenta el mercado?</h2><p>A {usd(P, 2)} el mercado paga {FN['pe']['ttm_gaap']}x la utilidad UDM GAAP (UPA {usd(T['eps'], 2)}, que incluye ganancias por inversiones: en nueve meses la brecha GAAP/no-GAAP es de US$0.78 por acción), {FN['pe']['fy27e_ng']}x la UPA no-GAAP FY2027 que sale de la guía ({usd(FN['FY27e']['eps_ng'], 2)}, ya con compensación en acciones) y {FN['pe']['fy28e_cons']}x la UPA de consenso FY2028 de US${CONS['fy28_eps_ng']}. Un múltiplo tan bajo para un crecimiento de +103% no es una ganga automática: indica que el mercado no cree en el consenso de ventas FY2028 (US$725.7 mil M, +71.5%) o exige una prima por riesgo de gobierno. Mi base de US$560 mil M (+32% sobre FY2027e) implica {FN['pe']['fy28e_own']}x. <b>Una UPA futura alta no es descuento:</b> el múltiplo forward sólo cae si el crecimiento ocurre.</p>
<div class="twocol p3cols"><div class="chartbox"><b>P/U histórico al cierre de cada ejercicio (x)</b>{multi_line(xs2, series, 125, hline=H['pe_nvda_median_10y'])}<small>NVDA: precio al cierre del ejercicio ÷ UPA GAAP diluida de ese ejercicio (ajustada por splits 4:1 de 2021 y 10:1 de 2024); pares: último ejercicio presentado a esa fecha; "Hoy" = UDM GAAP. Valores &gt;125x fuera de escala (AMD FY23-25 hasta 368x; AVGO FY24 158x). Utilidades GAAP, incluyen partidas extraordinarias.</small></div>
<div><b class="tt">Comparables — P/U (x)</b>{tbl(['Empresa', 'UDM GAAP', 'Año actual', 'Año +1'], comp_rows)}<p class="note">Pares: UPA GAAP diluida UDM desde SEC companyfacts y precio Yahoo Chart del 2026-12-09. Estimados forward de pares: sin dato primario verificable. NVDA año actual = UPA no-GAAP FY27e de la guía; año +1 = consenso.</p></div></div>
<h2>Matriz de sensibilidad UPA × múltiplo (US$ por acción)</h2>{tbl(['Múltiplo / UPA'] + [f'{n}<br>{u:.2f}' for n, u in eps_cols], rows, 'sens')}
<p class="note">Caso base resaltado: {usd(M['po_eps'], 2)} × {M['po_mult']}x = {usd(M['po'])}. Columna FY2027e = UPA no-GAAP (con SBC) derivada de la guía del T4; FY2028e consenso = US$16.61 (S&amp;P Global vía StockAnalysis, 2026-12-09). Los precios de la matriz son ilustraciones aritméticas, no pronósticos ni valor intrínseco.</p>
'''
# (el parrafo anterior se reemplaza abajo con el calculo explicito)
fcf_ps = FN['fcf_ttm_company'] / RT
req_price = P * 1.15
p3 = p3 + f'''<h2>Segundo método: FCF por acción</h2><p>FCF UDM por acción {usd(fcf_ps, 2)} (US${bn(FN['fcf_ttm_company'])} mil M ÷ {RT/1000:,.1f} mil M de acciones); rendimiento de flujo libre {FN['fcf_yield_ttm_pct']}% a {usd(P, 2)}. Con la guía del T4 (US$130 mil M de ventas) el precio equivale a ~{P/ (FN['fcf_ttm_company']/RT):.0f}x el FCF UDM por acción. Para un retorno de 15% sin cambio de múltiplo el FCF por acción debe crecer 15%; con FCF/acción creciendo +86% en nueve meses (FCF 9M +84%, acciones diluidas −1.0%) la condición se cumple en el periodo reportado, <b>pero ese FCF incluye anticipos de clientes</b> (US$15.6 mil M en el primer semestre, 10-Q T2) y un aumento de inventarios y cuentas por cobrar que debe cobrarse.</p>
<h2>Valuación inversa: ¿qué UPA FY2028 necesita el precio actual?</h2>{tbl(['Múltiplo de salida', 'UPA para 0% (precio sin cambio)', 'UPA para +15%', 'UPA para +30%', 'vs. bajista 8.36', 'vs. base 12.51', 'vs. consenso 16.61'], [[f'{m}x', f'{P/m:.2f}', f'{P*1.15/m:.2f}', f'{P*1.3/m:.2f}', 'cubre' if P*1.15/m <= 8.36 else 'no cubre', 'cubre' if P*1.15/m <= 12.51 else 'no cubre', 'cubre' if P*1.15/m <= 16.61 else 'no cubre'] for m in (8, 10, 12, 14, 16, 18)])}
<p class="note">UPA requerida = precio × (1 + retorno) ÷ múltiplo de salida. «Cubre» compara el +15% con el escenario correspondiente de la página 7. Si el mercado vuelve a 14x, basta una UPA FY2028 de {P*1.15/14:.2f} (+{(P*1.15/14/FN['FY27e']['eps_ng']-1)*100:.0f}% sobre FY2027e) para ganar 15%: el precio actual descuenta mucho menos crecimiento que el consenso (+72%) <b>o</b> un múltiplo menor al histórico; el 10-Q ya confirmó las cifras; cuál lectura es la correcta depende ahora de la investigación y de la guía del T1 FY28.</p>
<h2>Qué tendría que ser verdad</h2>{ul(['<b>Para el caso base:</b> ventas FY2028 de US$560 mil M (+32% sobre FY2027e), margen bruto ≥ 72% y gastos operativos ≤ US$47 mil M; es decir, que el T4 FY27 de US$130 mil M no sea el techo trimestral (US$140 mil M por trimestre en promedio durante FY2028).', '<b>Para no perder:</b> que las cifras del T3 no se reexpresen y que la investigación no derive en sanciones que reduzcan envíos o licencias.', '<b>Para el consenso:</b> ventas FY2028 de US$725.7 mil M exigen US$181 mil M por trimestre en promedio: casi 40% sobre la guía del T4.'])}'''

# ================================================================== PAGINA 4
def row(label, vals, f=lambda v: f'{v:,.0f}'):
    return [label] + [('n/d' if v is None else f(v)) for v in vals]
cols = ['FY2024', 'FY2025', 'FY2026', 'UDM T3 FY27', 'FY2027e*', 'FY2028e**']
fy27e = FN['FY27e']; s_base = items[1]
rev_v = [FY['FY2024']['rev'], FY['FY2025']['rev'], FY['FY2026']['rev'], T['rev'], fy27e['rev'], s_base['rev']]
oi_v = [FY['FY2024']['oi'], FY['FY2025']['oi'], FY['FY2026']['oi'], T['oi'], fy27e['oi'], s_base['oi']]
ni_v = [FY['FY2024']['ni'], FY['FY2025']['ni'], FY['FY2026']['ni'], T['ni'], fy27e['ni'], s_base['ni']]
da_v = [FY['FY2024']['da'], FY['FY2025']['da'], FY['FY2026']['da'], T['da'], F9['da'] + 1300, None]
ebitda_v = [o + d if d is not None else None for o, d in zip(oi_v, da_v)]
eps_v = [FY['FY2024']['eps'], FY['FY2025']['eps'], FY['FY2026']['eps'], T['eps'], fy27e['eps_gaap'], s_base['eps']]
growth = [None, rev_v[1] / rev_v[0] * 100 - 100, rev_v[2] / rev_v[1] * 100 - 100, T['rev'] / FY['FY2026']['rev'] * 100 - 100, fy27e['rev'] / FY['FY2026']['rev'] * 100 - 100, s_base['rev'] / fy27e['rev'] * 100 - 100]
fcf_v = [FY['FY2024']['fcf'], FY['FY2025']['fcf'], FY['FY2026']['fcf'], FN['fcf_ttm_company'], None, None]
est_rows = [row('Ingresos', rev_v), row('Variación (%)', growth, lambda v: f'{v:+.1f}%'), row('Utilidad operativa', oi_v), row('Margen operativo', [o / r * 100 for o, r in zip(oi_v, rev_v)], lambda v: f'{v:.1f}%'),
            row('EBITDA (UO + D&A)', ebitda_v), row('Margen EBITDA', [None if e_ is None else e_ / r * 100 for e_, r in zip(ebitda_v, rev_v)], lambda v: f'{v:.1f}%'),
            row('Utilidad neta', ni_v), row('Margen neto', [n / r * 100 for n, r in zip(ni_v, rev_v)], lambda v: f'{v:.1f}%'), row('UPA GAAP diluida (US$)', eps_v, lambda v: f'{v:.2f}'), row('FCF (CFO − capex)', fcf_v)]
w9 = -(42642 + 18352 + 7846) + 8550 + 9666 + 3867
w9p = -10325 - 9703 + 857 + 2032 + 4204 + 1311
assert w9 == -46757
bridge = [['EBITDA (UO + D&A)', n0(FY['FY2025']['oi'] + FY['FY2025']['da']), n0(FY['FY2026']['oi'] + FY['FY2026']['da']), n0(F9p['oi'] + F9p['da']), n0(F9['oi'] + F9['da'])],
          ['Cambio en capital de trabajo (9M)', 'n/d', 'n/d', n0(w9p), n0(w9)], ['Intereses, impuestos y otros', 'n/d', 'n/d', 'n/d', 'n/d'],
          ['Flujo operativo (CFO)', n0(FY['FY2025']['cfo']), n0(FY['FY2026']['cfo']), n0(F9p['cfo']), n0(F9['cfo'])], ['CAPEX (PP&E e intangibles)', n0(-FY['FY2025']['capex']), n0(-FY['FY2026']['capex']), n0(-F9p['capex'] + 97), n0(-(F9['capex'] - 147))],
          ['FCF (definición de la empresa)', 'n/d', n0(FN['FCF_company']['FY2026']), n0(FN['FCF_company']['9M26']), n0(FN['FCF_company']['9M27'])], ['Dividendos pagados', n0(-834), n0(-974), n0(-732), n0(-12316)], ['Recompras de acciones', n0(-33706), n0(-40086), n0(-36271), n0(-61166)],
          ['Efectivo + bonos − deuda (neto)', n0(43210 - 8463), n0(49670 - 8468), 'n/d', n0(M['net_cash_m'])]]
assert (FY['FY2025']['oi'] + FY['FY2025']['da']) == 83317
ret = M['returns_pct']
p4 = f'''<div class="twocol p4cols"><div><h2>Información de la acción</h2>{tbl(['Dato', 'Valor'], [['Precio (cierre 12-09)', usd(P, 2)], ['Acciones (m, básicas T3 FY27)', n0(RT)], ['Capitalización (US$ m)', n0(M['market_cap_m'])], ['Efectivo+bonos − deuda LP (US$ m)', n0(M['net_cash_m'])], ['Valor empresa (US$ m)', n0(M['ev_m'])],
['Beta 2 años vs SPY', f"{M['beta_2y']:.2f}"], ['Volumen prom. 3M (m)', f"{M['avg_vol_3m_m']:.1f}"], ['Rango 52 sem. (cierres)', f"{usd(TECH['lo52'], 2)} – {usd(TECH['hi52'], 2)}"], ['Caída desde máximo 52s', f"{TECH['drawdown_from_hi_pct']:.1f}%"]])}
{tbl(['Rend. 1M', '3M', '6M', '1A', '3A', '5A'], [[pc(ret[k], 1, True) for k in ['1M', '3M', '6M', '1A', '3A', '5A']]])}<p class="note">Retornos al cierre del 2026-12-09 (Yahoo Chart, ajustado por splits). Máx. retroceso de 10 años: {M['ten_year_max_dd_pct']}% (cierre del {M['ten_year_max_dd_date']}).</p>
<h2>Múltiplos y estimados</h2>{tbl(['Métrica', 'Valor', 'Base'], [['P/U UDM GAAP', f"{FN['pe']['ttm_gaap']}x", f"UPA {usd(T['eps'], 2)}"], ['P/U FY27e no-GAAP (guía)', f"{FN['pe']['fy27e_ng']}x", f"UPA {usd(fy27e['eps_ng'], 2)}"], ['P/U FY28e consenso', f"{FN['pe']['fy28e_cons']}x", 'UPA 16.61'], ['P/U FY28e base propio', f"{FN['pe']['fy28e_own']}x", f"UPA {usd(M['po_eps'], 2)}"], ['EV/EBITDA UDM', f"{FN['ev_ebitda_ttm']}x", f"EBITDA {n0(T['ebitda'])}"], ['Rend. FCF UDM', f"{FN['fcf_yield_ttm_pct']}%", 'sobre capitalización'], ['Deuda LP/EBITDA', f"{FN['debt_ebitda']:.2f}x", 'US$32.4 mil M'], ['ROIC UDM (NOPAT 17%)', f"{FN['roic']['a']}% ({FN['roic']['b']}–{FN['roic']['c']}%)", 'rango por tratamiento']])}
<h2>Estimados financieros (US$ m)</h2>{tbl(['Renglón'] + cols, est_rows)}<p class="note">*FY2027e = 9M reales + guía T4 (ventas 130,000; margen bruto 71.5%; gastos operativos GAAP 11,000; impuesto 17%); es composición propia de la guía, no una predicción adicional. **FY2028e = caso base propio (ventas 560,000; GM 72%). UDM = FY26 − 9M FY26 + 9M FY27. D&amp;A del T4 supuesta en 1,300. Consenso (no-GAAP, S&amp;P Global): ventas FY27 423,130 / FY28 725,700; UPA 9.65 / 16.61.</p>
<h2>Puente de flujo y retorno de capital (US$ m)</h2>{tbl(['Concepto', 'FY2025', 'FY2026', '9M FY26', '9M FY27'], bridge)}<p class="note">9M FY27: el capital de trabajo restó US$46.8 mil M (cuentas por cobrar −42,642; inventarios −18,352; otros activos −7,846; proveedores +8,550; pasivos acumulados +9,666; otros LP +3,867). Intereses, impuestos pagados y otros: n/d (no reconstruidos en esta versión). Efectivo+bonos−deuda excluye US$44.2 mil M de acciones negociables y US$65.5 mil M de inversiones no negociables.</p></div>
<div><h2>Series accionarias y derechos</h2>{tbl(['Clase', 'Voto', 'Observación'], [['Acciones ordinarias (única)', '1 voto por acción', 'Proxy 2026-05-12; sin clases con derechos diferenciales'], ['Recompra (autorización restante)', '—', 'US$227.3 mil M (T3 FY27)'], ['Dividendo trimestral', '—', 'US$0.25 (pago 2026-12-23)']])}
<h2>Principales accionistas</h2>{tbl(['Titular', 'Acciones (m)', '%', 'Fecha dato'], [['BlackRock, Inc.', '1,805.9', '7.43%', '13G/A, 2023-12-31 (ajustada por split)'], ['Vanguard Capital Management', '1,777.4', '7.31%', '13G, 2026-03-31'], ['Jen-Hsun Huang', '870.6', '3.58%', 'Proxy, 2026-03-23'], ['Directores y funcionarios (14)', '957.3', '3.94%', 'Proxy, 2026-03-23'], ['Acciones en circulación', '24,220.5', '100%', 'Récord 2026-04-27']])}<p class="note">Los porcentajes de BlackRock son de 2023: no son tenencia actual. Un 13G de Vanguard Capital Management cubre un afiliado, no todo Vanguard.</p>
<h2>Dilución y retorno de capital</h2><p>Acciones diluidas promedio: 24,287 m en 9M FY27 contra 24,542 m en 9M FY26 (−1.0%); T3: 24,186 contra 24,483 (−1.2%). Compensación en acciones: US$6,042 m en nueve meses (5.3% del FCF del periodo); recompras de US$61,166 m en el mismo periodo. La recompra neutralizó la dilución, pero a precios más altos que el actual.</p>
<h2>Insiders (Forms 4, 2026-08-15 a 2026-12-09)</h2><p><b>Compras con dinero propio en mercado abierto: {INS_BUYS}.</b> Ventas por código S:</p>{tbl(['Insider', 'Cargo', 'Fechas', 'Acciones', 'Precio prom.', 'US$ m', '10b5-1'], INS_ROWS)}<p class="note">Fuente: Forms 4 de SEC EDGAR (data/insiders.json). «No indicado»: ningún footnote del Form 4 menciona un plan 10b5-1; no prueba que sea discrecional. La ausencia de compras es evidencia positiva faltante, no una señal de venta.</p>
<h2>Retorno de capital — 9M FY27</h2>{tbl(['Concepto', 'US$ m', '% del FCF'], [['Recompras', '61,166', f"{61166/113672*100:.0f}%"], ['Dividendos', '12,316', f"{12316/113672*100:.0f}%"], ['Total devuelto', '73,482', f"{73482/113672*100:.0f}%"], ['FCF del periodo (empresa)', '113,672', '100%'], ['Compensación en acciones (no monetaria)', '6,042', f"{6042/113672*100:.1f}%"]])}<p class="note">En el T3 devolvió US$28.1 mil M (recompras 22,122 + dividendos 6,026); autorización restante US$227.3 mil M tras ampliar en US$150 mil M en sep-2026. El dividendo trimestral pasó de US$0.01 a US$0.25 en mayo de 2026 (8-K 2026-05-20).</p></div></div>'''

# ================================================================== PAGINA 5
pdates = TECH['series']['dates']
_, _ = None, None
import json as _j
raw = _j.load(open(HERE / 'data' / 'NVDA_chart.json'))['chart']['result'][0]
import datetime as dt
allp = [(dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat(), c) for t, c in zip(raw['timestamp'], raw['indicators']['quote'][0]['close']) if c is not None and dt.datetime.fromtimestamp(t, dt.UTC).date().isoformat() <= '2026-12-09']
yr = allp[-252:]
CLOSES = dict(allp)
rdates = [d for d, _ in yr]; rpx = [c for _, c in yr]
ratings = CONS['ratings']
def ratings_svg(w=250, h=96):
    order = [('Compra fuerte', ratings['strong_buy'], TEAL), ('Compra', ratings['buy'], TURQ), ('Mantener', ratings['hold'], LAV), ('Venta', ratings['sell'], CORAL), ('Venta fuerte', ratings['strong_sell'], RED)]
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; mx = max(v for _, v, _ in order); y = 4
    for nm, v, col in order:
        bw = 130 * v / mx; s += txt(0, y + 8, nm, 6.4) + f'<rect x="64" y="{y}" width="{max(bw, .8):.1f}" height="10" fill="{col}"/>' + txt(64 + bw + 3, y + 8, f'{v}', 6.6, 700); y += 17
    return s + '</svg>'
p5 = f'''<h2>Consenso del mercado — 2026-12-09</h2><div class="twocol"><div><p><b>{CONS['n']} analistas</b> (S&amp;P Global Market Intelligence, vía StockAnalysis.com, descargado el 2026-12-09 13:45 ET). Objetivo promedio <b>US${CONS['pt_mean']}</b> ({(CONS['pt_mean']/P-1)*100:+.0f}% vs {usd(P, 2)}), mediana US${CONS['pt_median']:.0f}, mínimo US${CONS['pt_low']:.0f}, máximo US${CONS['pt_high']:.0f}. Calificación consenso: Compra.</p><p class="note">Fechas de los objetivos individuales: varias recientes (Canaccord inicia con US$180 el 2026-12-09; Bernstein mantiene US$200 el 12-08; Bank of America mantiene US$280 el 12-08; Argus baja de US$220 a US$175 el 12-08), pero el promedio incluye objetivos anteriores a la NT 10-Q, a la caída del 2026-12-04 y al 10-Q presentado el 12-09 tras el cierre; las firmas aún no reaccionan. No es un valor intrínseco.</p></div><div class="chartbox"><b>Distribución por recomendación (n = {CONS['n']})</b>{ratings_svg()}<small>En jul-2026 eran 48 compra fuerte, 10 compra, 2 mantener, 0 venta y 1 venta fuerte (StockAnalysis): hoy hay 12 «mantener», es decir, el sesgo positivo se ha erosionado.</small></div></div>
<div class="chartbox"><b>Precio de la acción y objetivos (US$) — últimos 12 meses, cierres diarios</b>{price_chart(rdates, rpx, lines=[('Consenso promedio US$' + f"{CONS['pt_mean']:.0f}", CONS['pt_mean'], TEAL), ('PO propio base US$' + f"{M['po']:.0f}", M['po'], CORAL)], marks=[('2026-11-11', 'Renuncia', RED), ('2026-11-20', 'Mín. 125.53', RED), ('2026-11-23', 'Reinstalado', TEAL), ('2026-12-04', 'NT 10-Q', RED)], ymin=100, ymax=260, h=128)}<small>Fuente: Yahoo Chart (cierres ajustados por splits); eventos de los 8-K del 2026-11-12, 2026-11-23 y NT 10-Q del 2026-12-04. Consenso fechado 2026-12-09; PO propio fechado 2026-12-09.</small></div>
<h2>Consenso frente a mi estimación</h2>{tbl(['Métrica', 'Consenso (no-GAAP)', 'Mi estimación', 'Diferencia', 'Lectura'], [['Ventas FY2027 (US$ m)', n0(CONS['fy27_rev']), n0(FN['FY27e']['rev']), f"{(FN['FY27e']['rev']/CONS['fy27_rev']-1)*100:+.1f}%", '9M reales + guía T4; sin ventaja sobre el consenso'], ['UPA FY2027 (US$)', f"{CONS['fy27_eps_ng']:.2f}", f"{FN['FY27e']['eps_ng']:.2f}", f"{(FN['FY27e']['eps_ng']/CONS['fy27_eps_ng']-1)*100:+.1f}%", 'No-GAAP con SBC'], ['Ventas FY2028 (US$ m)', n0(CONS['fy28_rev']), n0(items[1]['rev']), f"{(items[1]['rev']/CONS['fy28_rev']-1)*100:+.1f}%", 'Mi base supone +32% a/a; el consenso +71.5%'], ['UPA FY2028 (US$)', f"{CONS['fy28_eps_ng']:.2f}", f"{items[1]['eps']:.2f}", f"{(items[1]['eps']/CONS['fy28_eps_ng']-1)*100:+.1f}%", 'La diferencia de ventas pesa más que la de margen'], ['Objetivo a 12 meses (US$)', f"{CONS['pt_mean']:.2f}", f"{M['po']:.0f}", f"{(M['po']/CONS['pt_mean']-1)*100:+.1f}%", 'El consenso es previo al 10-Q del 12-09']])}
<h2>Reacción del precio a cada evento (cierres, US$)</h2>{tbl(['Evento', 'Fecha', 'Cierre previo', 'Cierre', 'Variación'], [['Renuncia de J. Huang', '2026-11-11/12', usd(M['price_events']['2026-11-11'], 2), usd(CLOSES['2026-11-12'], 2), f"{(CLOSES['2026-11-12']/M['price_events']['2026-11-11']-1)*100:+.1f}%"], ['Resultados T3 FY27 (8-K tras cierre)', '2026-11-17/18', usd(M['price_events']['2026-11-17'], 2), usd(CLOSES['2026-11-18'], 2), f"{(CLOSES['2026-11-18']/M['price_events']['2026-11-17']-1)*100:+.1f}%"], ['Reinstalación de Huang', '2026-11-20/23', usd(M['price_events']['2026-11-20'], 2), usd(M['price_events']['2026-11-23'], 2), f"{(M['price_events']['2026-11-23']/M['price_events']['2026-11-20']-1)*100:+.1f}%"], ['NT 10-Q (tras cierre) / reporte previo del retraso', '2026-12-03/04', usd(M['price_events']['2026-12-03'], 2), usd(M['price_events']['2026-12-04'], 2), f"{(M['price_events']['2026-12-04']/M['price_events']['2026-12-03']-1)*100:+.1f}%"], ['Sesión siguiente', '2026-12-04/08', usd(M['price_events']['2026-12-04'], 2), usd(M['price_events']['2026-12-08'], 2), f"{(M['price_events']['2026-12-08']/M['price_events']['2026-12-04']-1)*100:+.1f}%"]])}<p class="note">El 10-Q T3 FY27 se aceptó a las 21:41 UTC del 12-09, después del cierre: su reacción se verá el 12-10. El NT 10-Q se aceptó a las 21:45 UTC del 12-04, también después del cierre; la caída del 12-04 la explica un reporte de prensa previo y el sector. Las causas atribuidas por la prensa no son verificables en filings.</p>
<div class="contact"><div><b>Vboveda Research</b><br>Elaborado con IA personal<br>Formato inspirado en GBM Research</div><div><b>Alcance</b><br>Análisis personal de NVDA, modo comprar / análisis completo, actualizado tras el 10-Q del T3 FY27. No es un reporte de GBM.</div><div><b>Corte</b><br>Datos hasta 2026-12-09 (cierre 21:00 UTC). 10-Q T3 FY27 presentado a las 21:41 UTC; su efecto en precio y consenso aún no se observa.</div></div>
<h2>Declaraciones y límites</h2><div class="twocol"><p>Este documento resume el análisis de una sola persona asistida por IA a partir de filings de la SEC, comunicados de resultados y fuentes de mercado fechadas. Las cifras del tercer trimestre provienen del 10-Q del 2026-12-09 y coinciden con el comunicado (8-K): <b>no son auditadas</b>, y la empresa informó que sus conclusiones previas de control interno ya no deben usarse. El precio objetivo y los escenarios son estimaciones propias con probabilidades de juicio; no están calibrados ni son una garantía.</p><p>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. El plan de acción es condicional y no se ha registrado ninguna operación. El análisis no sustituye revisar el reporte del comité independiente ni la liquidación de costos, comisiones, tipo de cambio e impuestos aplicables a un residente en México en GBM.</p></div>'''

# ================================================================== PAGINA 6
q4 = FN['Q4FY26']; q1 = FN['Q1FY27']; q2 = Q['Q2FY27']; q3 = Q['Q3FY27']
qrows = [['T4 FY26 (ene-26)', n0(q4['rev']), '+73%', f"{q4['oi']/q4['rev']*100:.1f}%", f"{q4['eps']:.2f}", 'sin dato', 'sin dato'],
         ['T1 FY27 (abr-26)', n0(q1['rev']), '+85%', f"{q1['oi']/q1['rev']*100:.1f}%", f"{FN['F9_27']['eps']-q2['eps']-q3['eps']:.2f}", 'sin dato', '78,000 → +4.6%'],
         ['T2 FY27 (jul-26)', n0(q2['rev']), '+106%', f"{q2['oi']/q2['rev']*100:.1f}%", f"{q2['eps']:.2f}", 'sin dato', '91,000 → +5.7%'],
         ['T3 FY27 (oct-26)', n0(q3['rev']), '+103%', f"{q3['oi']/q3['rev']*100:.1f}%", f"{q3['eps']:.2f}", 'sin dato', '108,000 → +7.3%']]
dso_now = BS = FN['balance_q3']['ar'] / q3['rev'] * 91; dso_jan = 38466 / q4['rev'] * 91
p6 = f'''<div class="twocol"><div><h2>Resumen del negocio</h2><p>Vende plataformas de cómputo acelerado completas: chips (GPU, CPU Vera), redes, racks y software. Segmentación contable: <b>Compute &amp; Networking</b> (T2 FY27 US$88.3 mil M, utilidad operativa de segmento 62.7 mil M) y <b>Graphics</b>; por plataforma de mercado: Hyperscale, AI Clouds/Industrial/Enterprise y Edge. Ingresos por hardware con contratos de soporte menores (obligaciones de desempeño de más de un año: US$3.2 mil M).</p>
<p><b>Clasificación Lynch:</b> crecimiento rápido con componente cíclico (capex de IA de terceros). <b>Círculo de competencia:</b> a medias — entiendo el negocio de plataformas y su economía; no puedo modelar con precisión la demanda de IA a 3 años ni el riesgo legal/regulatorio. <b>Foso:</b> fuerte (ecosistema CUDA, pila completa, escala de suministro).</p></div>
<div><h2>Salud financiera</h2><p>Bandera: <b>mejorando en operación; deteriorando en gobierno y calidad de balance</b>. Margen operativo de 65.0% (T4 FY26) a 66.9% (T3 FY27) y utilidad operativa de US${bn(q3['oi'])} mil M (+115% a/a); pero el margen bruto bajará a 71–72% en el T4 por la mezcla de Rubin (guía), cuentas por cobrar suben a ~{dso_now:.0f} días de ventas (de ~{dso_jan:.0f}) e inventarios a US$39.7 mil M.</p></div></div>
<h2>Últimos cuatro trimestres — US$ m (UPA GAAP en US$)</h2>{tbl(['Trimestre', 'Ingresos', 'Crec. a/a', 'Margen op.', 'UPA GAAP', 'vs. consenso', 'Real vs. guía propia'], qrows)}<p class="note">T4 FY26 y T1 FY27 son derivados (FY − 9M; 9M − T3 − T2); las tasas de crecimiento vienen de los comunicados. Consenso de UPA por trimestre: sin dato primario. Guía del T4 FY27: US$130.0 mil M ±3%, margen bruto 71.0–72.0%, gastos operativos GAAP ~US$11.0 mil M, sin ventas de cómputo de centros de datos a China.</p>
<h2>Último trimestre y último año completo, línea por línea</h2>{tbl(['Renglón (US$ m)', 'T3 FY27', 'T3 FY26', 'Qué significa', 'FY2026', 'FY2025'],
[['Ingresos', '115,844', '57,006', '+103%: volumen y Rubin; favorable', n0(FY['FY2026']['rev']), n0(FY['FY2025']['rev'])], ['Costo de ingresos', '29,168', '15,157', 'Sube menos que ventas; margen bruto 74.8% (+1.4 pts)', '62,475', '32,639'], ['I+D', '7,454', '4,705', '+58%: inversión deliberada en Rubin/Vera', '18,497', '12,914'],
['SG&amp;A', '1,702', '1,134', '+50%, mucho menor que ventas', 'sin dato', 'sin dato'], ['Utilidad operativa', '77,520', '36,010', '+115%: apalancamiento operativo', n0(FY['FY2026']['oi']), n0(FY['FY2025']['oi'])], ['Otros ingresos, neto', '1,497', '1,926', 'Marcas de inversiones; 9M: +25,636 (no recurrente)', 'n/d', 'n/d'],
['Utilidad neta', '65,287', '31,910', 'Tasa efectiva 17.4%', n0(FY['FY2026']['ni']), n0(FY['FY2025']['ni'])], ['Flujo operativo', '48,253', '23,750', 'Incluye −18,052 en cuentas por cobrar', n0(FY['FY2026']['cfo']), n0(FY['FY2025']['cfo'])], ['CAPEX (PP&E e intang.)', '4,422', '1,637', 'Casi 3x: capacidad propia y I+D', n0(FY['FY2026']['capex']), n0(FY['FY2025']['capex'])], ['FCF (empresa)', '43,777', '22,089', '+98% a/a', '96,676', 'n/d']])}
<p class="note">Compensación en acciones T3: US$2,088 m (no monetaria, recurrente; desde el T1 FY27 el no-GAAP la incluye). Depreciación y amortización T3: US$1,254 m. La brecha GAAP/no-GAAP de 9M (UPA 7.55 vs 6.77) viene de ganancias en acciones de US$25.5 mil M.</p>
<div class="twocol"><div><h2>Deuda y calidad del balance</h2>{ul([
'<b>Deuda:</b> US$32.4 mil M de notas senior (LP; US$33.5 mil M de principal al 2026-07-26 menos US$1.0 mil M amortizados en el T3); cupones 1.55%–5.625% con vencimientos 2026–2060; programa de papel comercial de US$25 mil M sin saldo. Se emitieron ~US$24.9 mil M en el primer semestre FY27.',
'<b>Liquidez:</b> efectivo US$29.1 mil M + bonos negociables US$24.4 mil M. Además US$44.2 mil M en acciones negociables y US$65.5 mil M en inversiones no negociables: <b>no son efectivo disponible</b>.',
'<b>Compromisos fuera del balance:</b> suministro US$390 mil M (de 279), nube y arrendamientos US$102 mil M (de 74; hasta 20 años, aún sin iniciar), garantías hasta US$105 mil M para el campus de OpenAI/SB Energy (efectivas por fases desde FY2029) más US$3.5 mil M y US$9.5 mil M de otros respaldos. Hasta hoy no se han pagado garantías.',
'<b>Adquisición pendiente:</b> Hugging Face, US$11.9 mil M + hasta US$1.0 mil M de retención; cierre esperado en 1S 2027 (8-K 2026-09-02): comprometida, no cerrada.'])}</div>
<div><div class="chartbox"><b>Ingresos trimestrales — US$ mil M</b>{spark_bars([q4['rev'], q1['rev'], q2['rev'], q3['rev'], 130000], ['T4 FY26', 'T1 FY27', 'T2 FY27', 'T3 FY27', 'T4 guía'], color=BLUE, h=92)}<small>T4 FY27 = punto medio de la guía (14 semanas).</small></div>
<div class="chartbox"><b>Calidad del FCF: FCF vs. capital de trabajo (9M, US$ mil M)</b>{spark_bars([FN['FCF_company']['9M26'], FN['FCF_company']['9M27'], abs(w9p), abs(w9)], ['FCF 9M FY26', 'FCF 9M FY27', '−ΔWC 9M FY26', '−ΔWC 9M FY27'], color=TURQ, h=92)}<small>−ΔWC = aumento de capital de trabajo (clientes, inventarios, otros) que absorbió caja; 9M FY27: US$46.8 mil M.</small></div></div></div>'''

# ================================================================== PAGINA 7
risks = [dict(name='Gobierno corporativo, control interno e investigación del consejo', p=4, i=5, sig='Informe del comité; acciones de SEC/DOJ/Comercio; nuevas debilidades; renuncia de PwC; reexpresión'),
         dict(name='Controles de exportación (envíos a Taiwán/China; Megaspeed)', p=3, i=5, sig='Multa, licencias revocadas, ventas reexpresadas'),
         dict(name='Financiación y concentración de clientes de IA (OpenAI, neoclouds)', p=3, i=5, sig='OpenAI por debajo de metas de ingresos; ejecución de garantías; DSO > 70 días'),
         dict(name='Ciclo del capex de IA y narrativa/valuación', p=3, i=4, sig='Guía T1 FY28 por debajo del consenso; GM < 70%'),
         dict(name='Ejecución, competencia y liderazgo (Rubin, memoria, ASIC propios, transición de CEO)', p=2, i=4, sig='Retrasos de Rubin; salida del CEO otra vez; fuga de ejecutivos')]
for r in risks: r['score'] = r['p'] * r['i']
risk_rows = [[str(i + 1), r['name'], f"{r['p']}", f"{r['i']}", f"{r['score']}", r['sig']] for i, r in enumerate(risks)]
scen_rows = [[s['name'], f"{s['prob']}%", n0(s['rev']), f"{s['gm_pct']:.0f}%", f"{s['eps']:.2f}", f"{s['multiple']}x", usd(s['price']), f"{s['ret_pct']:+.1f}%", s['assumption']] for s in items]
ep = SC['expected_price']; er = SC['expected_return_pct']
p7 = f'''<div class="twocol"><div><h2>Vientos de cola y de frente</h2>{ul([
'<b>Cola (+):</b> Rubin en envío con backlog de suministro asegurado; guía de US$130 mil M; recompras de US$22 mil M por trimestre con US$227 mil M de autorización; clientes y socios nombrados en el comunicado: CoreWeave, Google Cloud, Microsoft Azure, Oracle OCI, Nebius, Meta, OpenAI y Anthropic.',
'<b>Frente (−):</b> OpenAI y otros clientes financian capacidad con deuda y con garantías de NVIDIA (US$105 mil M); compras de memoria multianuales; competencia de aceleradores propios; límites a China (sin ventas de cómputo a China en la guía).',
'<b>Macro:</b> tasas altas y un dato de empleo de noviembre débil según prensa elevan el costo de financiar centros de datos.'])}
<h2>Catalizadores 3–12 meses (máximo tres)</h2>{tbl(['Fecha', 'Evento', 'Signo'], [['2026-12-10', 'Reacción del mercado y de los analistas al 10-Q (presentado tras el cierre del 12-09; cifras sin cambios, detalle de investigaciones y demandas)', '+ / −'], ['Sin fecha confirmada', 'Informe del comité independiente (Wachtell Lipton) y re-evaluación de envíos a Taiwán', '+ / −'], ['~fines de feb-2027 (estimada, no confirmada)', 'Resultados T4 FY27 y guía T1 FY28 (guía actual: 130.0 mil M ±3%)', '+ / −']])}
<h2>Mapa de riesgos</h2>{tbl(['#', 'Riesgo', 'P', 'I', 'P×I', 'Señal / umbral'], risk_rows)}</div>
<div><div class="chartbox"><b>Matriz probabilidad × impacto (1–5)</b>{risk_matrix(risks)}<small>Valoración cualitativa propia; los números corresponden a la tabla.</small></div>
<h2>Caso alcista vs. bajista</h2><p><b>Alcista:</b> el 10-Q ya confirmó las cifras sin cambios; la investigación no halla violaciones materiales de exportación; Rubin lleva las ventas FY2028 cerca de US$700 mil M y la acción converge a ~US$293 (18x UPA US$16.3).</p><p><b>Bajista:</b> OpenAI y neoclouds no obtienen financiación, cancelan o difieren pedidos, NVIDIA debe cubrir garantías y provisiona inventario/compromisos; la investigación encuentra incumplimientos de exportación; el múltiplo cae a 9x sobre UPA US$8.4 = US$75.</p>
<p><b>Pre-mortem:</b> «Estamos en 2028 y perdí 40%»: lo más probable es financiación de la demanda (clientes que dependen de crédito y de garantías propias) más una sanción de exportaciones, no una caída de competitividad.</p></div></div>
<h2>Escenarios a 12 meses (diciembre 2027) — precio = UPA FY2028e × múltiplo</h2>{tbl(['Caso', 'Prob.', 'Ventas FY28e', 'GM', 'UPA', 'P/U', 'Precio', 'Retorno', 'Supuestos'], scen_rows)}
<div class="twocol"><div class="chartbox"><b>Precio · probabilidad · retorno por escenario</b>{scen_bars()}<small>US$ por acción; retorno desde {usd(P, 2)}; probabilidades de juicio propio (30/50/20), <b>no calibradas</b>.</small></div><div><div class="callout"><b>Retorno esperado ponderado:</b> {pc(er, 1, True)}; precio esperado {usd(ep, 1)} frente a {usd(P, 2)}. <b>Margen de seguridad vs. base:</b> {(1 - P / M['po']) * 100:.1f}%. Sin retornos anualizados ni netos de impuestos (GBM/MX).</div><p class="note">Cálculo: Σ(prob × precio)/100 = {ep:.1f}; retorno = {ep:.1f}/{P:.2f} − 1. Bajista: ventas 420,000, GM 68%, gastos 46,000, otros 3,000, tasa 17%, 24,100 m acciones. Base: 560,000 / 72% / 47,000 / 4,000 / 17% / 23,900. Alcista: 700,000 / 73% / 49,000 / 5,000 / 17% / 23,800. FY2028 = ejercicio que termina en enero-2028; el precio a 12 meses supone que el mercado valora ese ejercicio ya cercano. Ilustraciones, no pronósticos ni valor intrínseco.</p></div></div>'''

# ================================================================== PAGINA 8
score_rows = [[a, b, f'{c}/{d}'] for a, b, c, d in SCORE['items']]
sma50, sma200 = TECH['sma50'], TECH['sma200']
ser = TECH['series']
wk = PORT['weights']
acct = PORT['total']
def pct_of(amount): return amount / acct * 100
price_zone = [['Entrada ideal', '≤ US$115', f'Retorno esperado ≥ 47%; FY28e base ≤ 9.2x UPA; 10-Q limpio (cumplido el 12-09)'], ['Máximo para abrir', f'US$135', f'Retorno esperado ~ +25% ({usd(ep, 0)}/135); requiere compuerta fundamental'],
              ['Agregar (2.º tramo)', '≤ US$120 o investigación cerrada', 'Sin hallazgo de violación de exportación (10-Q sin reexpresión: cumplido)'], ['Recortar', '> US$230 o peso > 8%', 'Precio cerca del consenso de US$236 o límite de banda'],
              ['Invalidación fundamental', 'Cualquier precio', 'Reexpresión, PwC se retira, sanción de exportación material, garantías ejecutadas'], ['Recompra tras venta', '≤ US$120', 'Con resultados limpios y tesis re-evaluada']]
p8 = f'''<div class="twocol p8cols" style="font-size:6.3pt;line-height:8.2pt"><style>.p8cols h2{{margin:3.5pt 0 2pt}}</style><div><h2>Historia en Vboveda</h2><p><b>Sin ficha ni tesis de NVDA en Empresas/.</b> Antecedentes: figuró en febrero de 2026 con 0.31088 títulos a costo US$183.77 (nota "Portafolio de Inversión", corte 2026-02-04) y como "Actual" en Metas del portafolio (IA/Semiconductores); ya no aparece en los cortes de noviembre ni diciembre y no hay registro de venta. Tampoco hay tesis previa que contrastar: <b>la tesis aquí es nueva</b>. Esa compra pasada y su costo no cuentan como razón para comprar o esperar hoy.</p>
<h2>Filtro inicial</h2>{tbl(['Criterio', 'Resultado'], [['Liderazgo / cuota', 'Pasa: líder en aceleradores de centros de datos; sin serie primaria de cuota (sin dato)'], ['Márgenes', 'Pasa: 74.8% bruto, 66.9% operativo; guía de GM a 71–72% por mezcla (explicado)'], ['Insiders', 'Alerta: 0 compras; venta de un director por ~US$0.9 mil M sin plan 10b5-1 indicado y ventas bajo 10b5-1'], ['Guía vs. consenso', 'Pasa con salvedad: supera su propia guía 3 trimestres; consenso por trimestre sin dato'], ['Veredicto del filtro', '<b>Pasa con alertas</b> (gobierno y control interno)']])}
<h2>Conviction Score</h2>{tbl(['Criterio', 'Evidencia', 'Puntos'], score_rows)}<p><b>Total {SCORE['total']}/100</b> (calidad 80 + descuento 20). El score ordena evidencia, <b>no es probabilidad ni sustituye el juicio</b>: refleja negocio y precio, pero no la calidad de gobierno ni el riesgo legal. PEG de 0.11 y el 25% de potencial a consenso están distorsionados por el ciclo y por objetivos previos al evento; sin ellos el score sería 80.</p><h2>Técnico</h2><p>Precio {usd(P, 2)} (cierre 12-09) vs. cierres diarios al {TECH['as_of']}: SMA50 US${sma50}, SMA200 US${sma200} (pendiente 20 sesiones {TECH['sma200_slope_20d_pct']:+.1f}%), RSI14 Wilder {TECH['rsi14']}. Precio {TECH['price_vs_sma200_pct']:.1f}% bajo SMA200 y {TECH['price_vs_sma50_pct']:.1f}% bajo SMA50: <b>contexto bajista, señal para no apresurarse</b>, no veto fundamental ni prueba de valor barato. Mínimo 52 sem. US${TECH['lo52']} ({TECH['lo52_date']}); recuperación que invalidaría la lectura bajista: cierre sostenido sobre la SMA50 (~US${sma50:.0f}).</p>
<div class="chartbox"><b>Precio con SMA50 y SMA200 (US$) — 130 sesiones</b>{price_chart(ser['dates'], ser['price'], bands=[('SMA50', ser['sma50'], CORAL), ('SMA200', ser['sma200'], TEAL)], w=270, h=105, ymin=100, ymax=250, marks=[('2026-11-20', 'Mín.', RED)])}{rsi_chart(ser['dates'], ser['rsi14'], w=270, h=50)}<small>Azul = precio; naranja = SMA50; verde azulado = SMA200. Yahoo Chart, cierres hasta 2026-12-09.</small></div>
<h2>Salida</h2><p><b>Total:</b> desaceleración que rompa el caso base, manipulación contable futura, nueva salida o conflicto del CEO, reexpresión de resultados, retiro de PwC, sanción o pérdida de licencias de exportación material, garantías ejecutadas por incumplimiento de clientes, o caída de GM &lt; 68% con guía a la baja. <b>Parcial:</b> precio &gt; US$230 o peso &gt; 8%. <b>Revisión inmediata</b> (no stop): −20% desde el costo de ejecución sin cambio fundamental.</p>
</div>
<div><h2>Encaje en la cartera (corte 2026-12-04, no cotización)</h2><p>6 de 7 acciones individuales; plaza libre = 1. Cartera: {', '.join(f'{k} {v:.1f}%' for k, v in wk.items())} sobre acciones visibles (US${PORT['stock_value']:,.2f}); cash US${PORT['cash']:.0f} (incluye 199 de la venta de ORCL; 255 con propuesta pendiente de ETF); total de referencia US${acct:,.2f}. Las ponderaciones vienen de capturas, no de saldos en vivo.</p>
<p><b>Compara con la posición más débil:</b> ZETA (8.0%) es la de menor convicción y menor tamaño, pero no hay evidencia para venderla a cambio de NVDA; NVDA, además, es proveedor de MSFT, GOOG y de la ORCL vendida: añadirla correlaciona la cartera con el mismo ciclo de capex de IA. <b>No propongo rotación.</b> Financiación posible: la reserva de 199 USD (no vender posiciones sanas).</p>
<h2>Mapa de precios (condicional)</h2>{tbl(['Zona', 'Precio', 'Condición'], price_zone)}<p class="note">No son órdenes ni stops. Un precio más bajo hace más barata la acción, no automáticamente mejor.</p>
<div class="chartbox"><b>Zonas de entrada frente a mis escenarios (US$)</b>{zone_chart([('A (máx. para abrir)', 135, BLUE), ('B (ideal)', 115, SAGE, 7.5)], [('Hoy', P, RED, -3), ('PO base', M['po'], BLUE, -3), ('Bajista', items[0]['price'], CORAL, -3), ('Alcista', items[2]['price'], TEAL, -3)], h=88, lo=55, hi=310)}<small>Franjas = zonas del mapa de precios: máximo para abrir (tramo A, US$135) y entrada ideal / tramo B (US$115); agregar y recompra ≤ US$120 caen entre ambas. Líneas = precio de hoy y escenarios de 12 meses.</small></div>
<h2>Plan por tramos — no ejecutado</h2>{tbl(['Tramo', 'Monto', '% cuenta', 'Condición'], [['Hoy', '0', '0%', 'No operar antes de ver la reacción del 12-10 (el 10-Q salió tras el cierre)'], ['A (inicial)', f'{acct*.015:,.0f} USD', '1.5%', 'Compuerta cumplida: 10-Q sin reexpresión ni renuncia de PwC; falta precio ≤ US$135 tras la sesión del 12-10 (cierre 12-09: US$132.82)'], ['B', f'{acct*.015:,.0f} USD', '1.5%', 'Informe del comité sin violación material de exportación, o precio ≤ US$115 (10-Q ya limpio)'], ['C', f'{acct*.02:,.0f} USD', '2.0%', 'Resultado T4 FY27 ≥ guía y GM ≥ 71%; techo agregado 5% (~US$280) hasta cierre de investigaciones, 8% después']])}
<p class="note">Presupuesto fijo sobre {usd(acct, 2)} (denominador congelado, no compone). Los tramos A+B ({acct*.03:,.0f} USD) caben en la reserva de 199 USD; el tramo C requiere aportaciones nuevas y compite con el ETF propuesto de 255 USD. Revisar tamaño mínimo y fraccionamiento en GBM; si el costo domina, combinar tramos A+B. Todo esto es hipotético.</p>
<h2>Sesgos y confianza</h2>{ul(['<b>Anclaje:</b> US$183.77 (compra anterior) y máximo de US$239 no son referencias; el negocio gana US$148 mil M al año.', '<b>FOMO / "barata porque cayó":</b> −45% no es margen de seguridad; el descuento es una respuesta a riesgo legal real.', '<b>Narrativa y recencia:</b> el drama del CEO domina el precio; el 10-Q descartó reexpresión, pero no cerró la investigación ni las demandas: no es ruido ni daño estructural comprobado.'])}
<p><b>Acción: tramo A habilitado, no ejecutado.</b> Cambio frente a la versión anterior (ESPERAR): el 10-Q confirmó las cifras sin reexpresión y sin renuncia del auditor, que era mi condición para abrir el tramo A. Confianza: <b>media-baja</b> — el negocio es de alta confianza y la fiabilidad contable mejoró, pero sigue abierta la investigación (SEC, DOJ, Comercio), hay cinco demandas colectivas y derivadas, y la dirección falló en reportar relaciones. <b>Qué vigilar:</b> (1) reacción del 12-10 y revisiones de analistas; (2) informe del comité y envíos a Taiwán; (3) guía T1 FY28 y DSO. <b>Qué cambiaría mi opinión:</b> un hallazgo de incumplimiento deliberado, una acción de SEC/DOJ contra la empresa o una reexpresión me llevaría a descartar la compra; un precio sobre US$135 tras el 12-10 la dejaría en espera.</p></div></div>'''

# ================================================================== PAGINA 9
src = [['8-K EX-99.1 comunicado T3 FY27 + CFO Commentary', '2026-11-17 (acept. 21:20 UTC)', 'Estados, no-GAAP, guía T4, plataformas, compromisos, garantías', 'sec.gov/Archives/edgar/data/1045810/000104581026000088'],
       ['10-Q T3 FY27 (oct-26)', '2026-12-09 (acept. 21:41 UTC)', 'Estados, debilidades materiales, litigios, clientes, garantías, geografía y plataformas del T3', '…/000104581026000101'],
       ['8-K Item 5.02 (compensación)', '2026-12-09 (evento 12-07)', 'Huang a US$1 y sin bono hasta FY2028; renuncia con pérdida de US$189 m en acciones; retención y bono de Kress', '…/000104581026000100'],
       ['NT 10-Q (Form 12b-25)', '2026-12-04 (21:45 UTC)', 'Retraso, investigación, debilidades materiales, no confiar en ICFR del 10-K', '…/000104581026000095/q3fy27nt10-q.htm'],
       ['8-K Item 5.02 (renuncia) / 8-K Item 5.02 (reinstalación)', '2026-11-12 / 2026-11-23', 'Huang renuncia 11-11; Kress CEO interina; Jones presidente; Huang reinstalado 11-22', '…/000104581026000082, …/000104581026000090'],
       ['10-Q T2 FY27 (jul-26)', '2026-08-26', 'Segmentos, geografía, clientes, deuda, garantías SB Energy', '…/000104581026000075'],
       ['10-K FY2026 (ene-26)', '2026-02-25', 'Estados anuales; SEC companyfacts para FY22–FY26', '…/000104581026000021'],
       ['8-K Item 8.01 (Hugging Face)', '2026-09-03', 'Precio US$11.9 mil M; cierre 1S 2027', '…/000104581026000078'],
       ['DEF 14A', '2026-05-12', 'Accionistas, derechos de voto (datos al 2026-03-23/04-27)', '…/000104581026000036'],
       ['Forms 4', '2026-08-15 a 2026-12-09', 'Ventas y ausencia de compras', 'data/insiders.json'],
       ['Yahoo Chart (NVDA, SPY, AVGO, MSFT, AMD)', '2026-12-09', 'Precios diarios ajustados por splits; cierre 12-09 a las 21:00 UTC', 'query1.finance.yahoo.com/v8/finance/chart'],
       ['S&amp;P Global vía StockAnalysis', '2026-12-09 13:45 ET', 'Consenso: 65 analistas, objetivo promedio 235.63, estimados', 'stockanalysis.com/stocks/nvda/forecast/'],
       ['Prensa (Axios, ABC News, The Hill, Motley Fool, Bloomberg Tax, Reuters vía Virginia Business)', '2026-11-08 a 2026-12-07', 'Contexto de la investigación, demanda derivada, OpenAI y filtración del retraso del 10-Q; <b>no verificado en filings</b>', 'ver nota de control']]
p9 = f'''<h2>Metodología aplicada</h2>{ul([
'Método vigente de análisis de acciones (Vboveda, 2026-12-04): consulta de historia, SEC como fuente primaria, filtro inicial, score de 100 puntos, valoración con dos métodos, catalizadores, riesgos, pre-mortem y mapa de precios; plantilla GBM v2.1 de nueve páginas.',
'Los resultados del T3 FY27 se tomaron del comunicado (8-K) y se verificaron contra el 10-Q presentado el 2026-12-09 (21:41 UTC): ingresos, utilidad operativa, utilidad neta, UPA, balance, flujo de caja, geografía y plataformas coinciden. <b>Esta versión reemplaza la del 2026-12-09 previa al 10-Q.</b>',
'UDM = ejercicio 2026 − 9M FY26 + 9M FY27; T4 FY26 = FY − 9M; T1 FY27 = 9M − T3 − T2; FCF = CFO − compras de PP&E e intangibles (− pagos de principal en la definición de la empresa).',
'ROIC = NOPAT (UO UDM × (1 − 17%)) ÷ capital invertido (patrimonio + deuda + arrendamientos LP − efectivo y bonos); alternas: sin restar efectivo; sin restar efectivo ni inversiones en acciones/no negociables.',
'P/U histórico: precio al cierre del ejercicio ÷ UPA diluida GAAP del ejercicio; las UPA históricas se ajustan por los splits de 2021 (4:1) y 2024 (10:1) desde SEC companyfacts.',
'Técnico: SMA50/SMA200 y RSI14 (Wilder) sobre cierres diarios hasta 2026-12-09 (el 10-Q se presentó después de ese cierre).'])}
<h2>Conviction Score y zonas</h2><p>Calidad 80: ROIC &gt; 15% (20), FCF positivo y creciente (20), deuda/EBITDA &lt; 2x (20), ingresos &gt; 15% (20). Descuento 20: PEG &lt; 1.5 (10), upside a consenso &gt; 25% (10). Sin dato = 0. Resultado: {SCORE['total']}/100. Las zonas de precio resultan de: retorno esperado = precio esperado ponderado ({usd(ep, 1)}) ÷ precio de entrada − 1; entrada ideal ≤ US$115 (≥ +47%), máximo US$135 (~+25%).</p>
<h2>Fuentes y fecha de corte (2026-12-09)</h2>{tbl(['Fuente', 'Fecha', 'Usado para', 'Dónde'], src)}
<h2>Divergencias y limitaciones</h2>{ul([
'<b>Control interno:</b> el 10-Q reconoce debilidades materiales (tono de la dirección, relaciones no reportadas, Speak Up Hotline) y que el ICFR del 10-K, la opinión de PwC sobre ICFR y las conclusiones de controles de los 10-Q previos ya no deben usarse; afirma que no causaron errores en estados anteriores ni en el T3. La remediación no tiene fecha y puede surgir más información.',
'<b>Consenso:</b> objetivo promedio de US$235.63 (13:45 ET del 12-09) incluye objetivos anteriores al 2026-12-04 y al 10-Q del 12-09; el 2026-12-03 el mismo agregador mostraba US$239.11 con 63 analistas. Estimados no-GAAP (con SBC desde FY27).',
'<b>Prensa:</b> las dudas sobre OpenAI y el Congreso provienen de medios; el 10-Q ya documenta la investigación del consejo, las investigaciones de SEC/DOJ/Comercio/estados, el gran jurado (citatorio de dic-2025), las demandas colectivas y derivadas y las debilidades materiales. Fecha y signo de algunos eventos pueden diferir entre fuentes.',
'<b>Sin dato:</b> cuota de mercado, consenso trimestral, estimados forward de pares, calendario oficial de resultados del T4 FY27 (fecha estimada, no confirmada), intereses/impuestos pagados del puente de flujo, SG&amp;A y otros anuales no reconstruidos.',
'<b>Probabilidades de escenarios:</b> de juicio propio, no calibradas ni estadísticas; el precio objetivo es una ilustración condicionada a que no se materialicen sanciones ni hallazgos graves en las investigaciones abiertas.',
'<b>Portafolio:</b> pesos y efectivo provienen de capturas del 2026-12-04 informadas por el usuario; no son saldos de GBM en vivo. Comisiones, spread, tipo de cambio e impuestos: por confirmar.'])}
<div class="callout"><b>Vboveda Research</b> — Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.<br>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. <b>No soy asesor financiero; la decisión es tuya.</b></div>'''

# ================================================================== CSS / HTML
css = f'''@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{FONT}) format('woff2');font-weight:100 700}}@page{{size:612pt 792pt;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0;background:#fff;color:#111;font-family:Plex,Arial,sans-serif}}
.page{{width:612pt;height:792pt;position:relative;overflow:hidden;padding:22pt 28pt 0;page-break-after:always;break-after:page;background:#fff}}.page:last-child{{page-break-after:auto}}
header{{height:38pt;display:flex;justify-content:space-between;align-items:flex-start;border-bottom:.5pt solid #ccc}}.date{{font-size:6.5pt;color:#555;margin-right:6pt}}.pill{{display:inline-block;background:{TEAL};color:#fff;border-radius:9pt;padding:2.5pt 8pt;font-size:6.5pt;font-weight:700}}.sect{{font-size:6pt;color:#555;margin-left:8pt}}.brand{{text-align:right;color:{TEAL};font-size:9.5pt;line-height:9.5pt;display:block}}
h1{{font-size:21pt;font-weight:250;line-height:24pt;margin:5pt 0 1pt;color:#111}}.subtitle{{color:{TEAL};font-size:8.5pt;font-weight:700;height:13pt}}
.content{{height:664pt;overflow:hidden;padding-top:2pt;font-size:7pt;line-height:9.3pt;position:relative}}
footer{{position:absolute;left:28pt;right:28pt;bottom:12pt;border-top:.4pt solid #ccc;padding-top:3pt;display:flex;justify-content:space-between;font-size:5.3pt;color:#555}}footer b{{font-size:8pt;color:#111}}
h2{{font-size:9pt;line-height:11pt;margin:5pt 0 2.5pt;border-bottom:.6pt solid #222;padding-bottom:1.5pt;font-weight:700}}h2.teal{{color:{TEAL};border-bottom-color:{TEAL}}}
p{{margin:1.5pt 0 4pt;text-align:justify}}ul,ol{{padding-left:11pt;margin:2pt 0 4pt}}li{{margin:0 0 2.5pt}}b.tt{{display:block;font-size:7.5pt;margin-bottom:2pt}}
.twocol{{display:grid;grid-template-columns:1fr 1fr;gap:11pt;margin:2pt 0}}.p1cols{{grid-template-columns:272pt 1fr;gap:10pt}}.p3cols{{grid-template-columns:1.35fr 1fr}}.p4cols{{grid-template-columns:1.35fr 1fr;gap:9pt}}.p8cols{{grid-template-columns:1fr 1fr;gap:9pt}}
.kpis{{display:flex;justify-content:space-between;gap:4pt;border-top:.5pt solid #bbb;border-bottom:.5pt solid #bbb;padding:3.5pt 0;font-size:6.6pt;margin:1pt 0 3pt}}
.hero{{color:{TEAL};font-size:8.5pt;font-weight:700;line-height:11pt;margin:3pt 0 5pt;text-align:left}}
.panel{{background:{PALE};border-radius:11pt;padding:8pt 9pt;margin-top:-1pt}}.panel h2{{margin-top:3pt}}.panel ol{{padding-left:10pt}}
.verdict{{background:{TEAL};color:#fff;border-radius:6pt;padding:5pt 7pt;margin-top:5pt;font-size:7pt}}
.svg{{width:100%;height:auto;display:block}}.chartbox{{margin:3pt 0 4pt}}.chartbox>b{{display:block;font-size:7pt;margin-bottom:1.5pt}}small,.note{{font-size:5.4pt;line-height:7pt;color:#555;display:block;text-align:left}}
.callout,.tag{{background:{PALE};border-left:2.5pt solid {TEAL};padding:5pt 6pt;margin:3pt 0 4pt;font-size:7pt}}
table{{border-collapse:collapse;width:100%;font-size:5.7pt;line-height:7.4pt;margin:2pt 0 4pt}}th{{background:{BLUE};color:#fff;text-align:left;font-weight:700;padding:2pt 2.5pt;vertical-align:bottom}}td{{border-bottom:.3pt solid #ddd;padding:1.8pt 2.5pt;vertical-align:top}}tbody tr:nth-child(even){{background:#F1F1F1}}
table.sens td,table.sens th{{text-align:center}}table.sens td:first-child{{background:#ECEEF8}}span.hl{{background:{TURQ};color:#fff;font-weight:700;padding:1.5pt 5pt;border-radius:2pt}}
.contact{{display:flex;gap:7pt;background:#EDEDED;border-radius:9pt;padding:8pt;margin:6pt 0}}.contact div{{flex:1;font-size:6.2pt;line-height:8.6pt;border-left:2pt solid {TEAL};padding-left:5pt}}
.p2 .content,.p3 .content,.p6 .content,.p7 .content{{font-size:6.9pt}}.p4 .content,.p8 .content,.p9 .content{{font-size:6.6pt;line-height:8.7pt}}.p9 table{{font-size:5.6pt}}'''
pages = [page(1, 'NVIDIA Corporation (NVDA)', p1, 'Perspectiva NEUTRAL: negocio sobresaliente, gobierno en investigación; tramo A habilitado tras el 10-Q', 'Portada y tesis'),
         page(2, 'Ventajas, barreras y flujo libre', p2, 'Pila completa, suministro asegurado y FCF de US$148.7 mil M UDM', 'Ventajas y economía'),
         page(3, 'Valuación', p3, f'PO 12m base {usd(M["po"])}: UPA FY2028e {usd(M["po_eps"], 2)} × {M["po_mult"]}x', 'Valuación'),
         page(4, 'Información financiera', p4, '', 'Datos de la acción y estados'),
         page(5, 'Consenso, precio y alcance', p5, '', 'Consenso y declaraciones'),
         page(6, 'Negocio y salud financiera', p6, '', 'Extensión Vboveda'),
         page(7, 'Macro, riesgos y escenarios', p7, '', 'Extensión Vboveda'),
         page(8, 'Análisis personal y decisión', p8, 'Acción: tramo A habilitado (compuerta del 10-Q cumplida) · plan por tramos condicionado, no ejecutado', 'Extensión Vboveda'),
         page(9, 'Metodología, fuentes y declaraciones', p9, '', 'Extensión Vboveda')]
doc = '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>NVIDIA (NVDA) — Reporte tipo GBM 2026-12-09</title><style>' + css + '</style></head><body>' + ''.join(pages) + '</body></html>'
out = OUT / 'NVDA_gbm_2026-12-09.html'
out.write_text(doc, encoding='utf-8')
print(out, len(doc), 'paginas', len(pages))
