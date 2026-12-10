# -*- coding: utf-8 -*-
"""gbm_lib — helpers compartidos de los reportes tipo GBM v2.3 (marca configurable).
Extraidos de nvda_2026-12-09/build_nvda.py (esqueleto vigente) y parametrizados. NO contiene datos de ninguna empresa.
Uso:  import gbm_lib as G ;  G.init(meta=..., tech=..., items=..., price=...) ;  html = G.page(1, 'Titulo', body, 'subtitulo', 'Seccion')
Contexto requerido por init(): meta['report_display'] (fecha visible), tech['as_of'] y tech['rsi14'] (rsi_chart), items (escenarios con name/prob/price/ret_pct), price."""
import base64, html, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
FONT = base64.b64encode((HERE.parent / 'data' / 'plex-400.woff2').read_bytes()).decode()
TEAL, BLUE, TURQ, CORAL, RED, NAVY, SAGE, LAV, GREY, PALE = '#006A7C', '#3E5DA8', '#2AB09E', '#E07C44', '#A43A43', '#1A2740', '#6F927D', '#B5B9DF', '#E3E3E3', '#F4F6F8'
BRAND = 'Singular Research'   # marca por defecto; se puede cambiar con meta['brand'] en init()
SIN_DATO = 'sin dato'
META = {'report_display': 'Mes DD, AAAA'}; TECH = {'as_of': '', 'rsi14': 0}; items = []; P = 0.0; ticker_label = 'EMPRESA'

def init(meta, tech=None, items=None, price=None):
    """Fija el contexto global que usan page(), rsi_chart() y scen_bars()."""
    g = globals(); g['META'] = meta
    if tech is not None: g['TECH'] = tech
    if items is not None: g['items'] = items
    if price is not None: g['P'] = price

def brand(): return META.get('brand') or BRAND
def e(x): return SIN_DATO if x is None else html.escape(str(x))
# Formateadores: None (null en el JSON) se muestra como «sin dato»; nunca se interpola ni se rellena con 0.
def n0(v): return SIN_DATO if v is None else f'{v:,.0f}'
def n1(v): return SIN_DATO if v is None else f'{v:,.1f}'
def usd(v, d=0): return SIN_DATO if v is None else ('US$' + v if isinstance(v, str) else f'US${v:,.{d}f}')
def bn(v_m, d=1): return SIN_DATO if v_m is None else f'{v_m/1000:,.{d}f}'
def pc(v, d=1, sign=False): return SIN_DATO if v is None else (f'{v:+.{d}f}%' if sign else f'{v:.{d}f}%')
def ul(items, cls=''): return f'<ul class="{cls}">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
def tbl(head, rows, cls='', hl_row=None):
    th = ''.join(f'<th>{h}</th>' for h in head)
    trs = ''
    for i, r in enumerate(rows):
        trs += '<tr' + (' class="hlrow"' if hl_row == i else '') + '>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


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

def multi_line(xs, series, ymax, w=340, h=150, ytick=20, hline=None, note=None, hline_label='Mediana'):
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 8, h - 26, 22, w - 6
    X = lambda i: left + (right - left) * i / (len(xs) - 1); Y = lambda v: bot - v / ymax * (bot - top)
    for t in range(0, int(ymax) + 1, ytick):
        s += f'<line x1="{left}" y1="{Y(t):.1f}" x2="{right}" y2="{Y(t):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(t) + 2, f'{t}x', 5.6, 400, '#555', 'end')
    for i, lb in enumerate(xs): s += txt(X(i), bot + 8, lb, 5.5, 400, '#555', 'middle', f'transform="rotate(-30 {X(i):.1f} {bot+8:.1f})"')
    if hline: s += f'<line x1="{left}" y1="{Y(hline):.1f}" x2="{right}" y2="{Y(hline):.1f}" stroke="#777" stroke-width=".7" stroke-dasharray="3 3"/>' + txt(right, Y(hline) - 2, f'{hline_label} {hline:.1f}x', 5.6, 400, '#555', 'end')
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
    top, bot, left, right = 10, h - 18, 26, w - 6; ymin = ymin if ymin is not None else min(price) * .9; ymax = ymax if ymax is not None else max([max(price)] + [v for _, v, _ in lines]) * 1.05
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
def page(n, title, body, subtitle='', section=''):
    """El pie lleva una version abreviada de la declaracion (cabe en una linea); el texto completo obligatorio va en la pagina 9 y lo exige gbm_blocks.verify_document."""
    sub = f'<div class="subtitle">{subtitle}</div>' if subtitle else '<div class="subtitle"></div>'
    return (f'<section class="page p{n}"><header><div><span class="date">{META["report_display"]}</span><span class="pill">{brand()} | Global Equities</span>'
            f'<span class="sect">{section}</span></div><div class="brandbox"><b class="brand">{brand().replace(" ", "<br>", 1)}</b></div></header>'
            f'<h1>{title}</h1>{sub}<div class="content">{body}</div>'
            f'<footer><span>Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM. Uso personal y educativo; no es asesoramiento financiero.</span><b>| {n}</b></footer></section>')



# ------------------------------------------------------------------ bloques añadidos en v2.2 (vigentes en v2.3) (origen: AAPL 2026-12-09, MELI 2026-12-09)
def rev_oi_chart(cats, rev, oi, om, w=270, h=150):
    """Barras de ventas y utilidad operativa (US$ m) con recuadro de margen operativo."""
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; top, bot, left, right = 22, h - 22, 8, w - 8; ymax = max(rev) * 1.1; n = len(cats); step = (right - left) / n; bw = step * .34
    Y = lambda v: bot - v / ymax * (bot - top)
    for i, c in enumerate(cats):
        cx = left + step * i + step / 2
        s += f'<rect x="{cx-bw-1:.1f}" y="{Y(rev[i]):.1f}" width="{bw:.1f}" height="{bot-Y(rev[i]):.1f}" fill="{BLUE}"/>' + txt(cx - bw / 2 - 1, Y(rev[i]) - 3, f'{rev[i]/1000:,.0f}', 5.8, 700, '#111', 'middle')
        s += f'<rect x="{cx+1:.1f}" y="{Y(oi[i]):.1f}" width="{bw:.1f}" height="{bot-Y(oi[i]):.1f}" fill="{TURQ}"/>' + txt(cx + bw / 2 + 1, Y(oi[i]) - 3, f'{oi[i]/1000:,.0f}', 5.8, 700, TEAL, 'middle')
        s += f'<rect x="{cx-12:.1f}" y="3" width="24" height="11" rx="2.5" fill="{GREY}"/>' + txt(cx, 11.2, f'{om[i]:.1f}%', 6, 400, '#111', 'middle') + txt(cx, bot + 9, c, 6, 400, '#444', 'middle')
    return s + f'<line x1="{left}" y1="{bot}" x2="{right}" y2="{bot}" stroke="#bbb" stroke-width=".5"/></svg>'

def zone_chart(zones, scen_lines, w=270, h=150, lo=None, hi=None):
    """Zonas de entrada. zones = [('A', precio, color), ...]; scen_lines = [('Hoy', precio, color, dy), ...] (dy = desfase vertical de la etiqueta)."""
    vals = [z[1] for z in zones] + [s[1] for s in scen_lines]; lo = lo if lo is not None else min(vals) * .85; hi = hi if hi is not None else max(vals) * 1.06
    top, bot, left, right = 8, h - 8, 34, w - 6; Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top); s = f'<svg viewBox="0 0 {w} {h}" class="svg">'
    step = max(10, int((hi - lo) / 6 / 10) * 10)
    for v in range(int(lo // step * step) + step, int(hi) + 1, step): s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#E2E5E8" stroke-width=".4"/>' + txt(left - 3, Y(v) + 2, f'{v}', 5.6, 400, '#555', 'end')
    for nm, v, col in zones:
        s += f'<rect x="{left}" y="{Y(v):.1f}" width="{right-left}" height="{bot-Y(v):.1f}" fill="{col}" opacity=".10"/><line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="4 3"/>' + txt(left + 4, Y(v) - 2.5, f'Tramo {nm} · US${v:,.0f}', 6.2, 700, col)
    for nm, v, col, dy in scen_lines: s += f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{col}" stroke-width=".9"/>' + txt(right, Y(v) + dy, f'{nm} US${v:,.0f}', 6, 700, col, 'end')
    return s + '</svg>'

def ratings_svg(r, w=250, h=96):
    """Distribucion de recomendaciones. r = dict(strong_buy, buy, hold, sell, strong_sell)."""
    order = [('Compra fuerte', r['strong_buy'], TEAL), ('Compra', r['buy'], TURQ), ('Mantener', r['hold'], LAV), ('Venta', r['sell'], CORAL), ('Venta fuerte', r['strong_sell'], RED)]
    s = f'<svg viewBox="0 0 {w} {h}" class="svg">'; mx = max(v for _, v, _ in order) or 1; y = 4
    for nm, v, col in order:
        bw = 130 * v / mx; s += txt(0, y + 8, nm, 6.4) + f'<rect x="64" y="{y}" width="{max(bw, .8):.1f}" height="10" fill="{col}"/>' + txt(64 + bw + 3, y + 8, f'{v}', 6.6, 700); y += 17
    return s + '</svg>'

def na(titulo, motivo):
    """Bloque que no aplica: conserva el titulo y registra el motivo (regla v2.2/v2.3: nunca se omite en silencio)."""
    return f'<h2>{titulo}</h2><p class="note">n/a: {motivo}</p>'

def make_css():
    """CSS del reporte (hoja de estilo unica v2.1/2.2)."""
    g = dict(globals()); exec(CSS_SRC, g); return g['css']

CSS_SRC = r"""css = f'''@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{FONT}) format('woff2');font-weight:100 700}}@page{{size:612pt 792pt;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0;background:#fff;color:#111;font-family:Plex,Arial,sans-serif}}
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
tr.hlrow td{{background:#FFF3C4;font-weight:600}}table.sens td,table.sens th{{text-align:center}}table.sens td:first-child{{background:#ECEEF8}}span.hl{{background:{TURQ};color:#fff;font-weight:700;padding:1.5pt 5pt;border-radius:2pt}}
.contact{{display:flex;gap:7pt;background:#EDEDED;border-radius:9pt;padding:8pt;margin:6pt 0}}.contact div{{flex:1;font-size:6.2pt;line-height:8.6pt;border-left:2pt solid {TEAL};padding-left:5pt}}
.p2 .content,.p3 .content,.p6 .content,.p7 .content{{font-size:6.9pt}}.p4 .content,.p8 .content,.p9 .content{{font-size:6.6pt;line-height:8.7pt}}.p9 table{{font-size:5.6pt}}'''
"""
