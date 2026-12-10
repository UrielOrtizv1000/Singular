# -*- coding: utf-8 -*-
"""galeria.py — catalogo visual de las graficas de motor/gbm_lib.py. Datos FICTICIOS ('EJEMPLO').
Uso:  python -I galeria.py        -> galeria.html, svg/*.svg, png/*.png
Opciones:  --no-png  (omite el render con Chrome)"""
import sys, inspect, subprocess, datetime, math, base64, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'motor'))
import gbm_lib as G

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
SVG_DIR, PNG_DIR = HERE / 'svg', HERE / 'png'
for d in (SVG_DIR, PNG_DIR): d.mkdir(exist_ok=True)

# ------------------------------------------------------------------ datos FICTICIOS (EJEMPLO)
PRICE = 100.0
PO = 110.0
ITEMS = [dict(name='Bajista', prob=25, price=70, ret_pct=-30.0, eps=4.0, multiple=17.5),
         dict(name='Base', prob=50, price=110, ret_pct=10.0, eps=5.5, multiple=20),
         dict(name='Alcista', prob=25, price=140, ret_pct=40.0, eps=6.5, multiple=21.5)]
G.init(meta=dict(report_display='Diciembre 09, 2026 · EJEMPLO'), tech=dict(as_of='2026-12-09', rsi14=58.3), items=ITEMS, price=PRICE)

# Tramos: precio = valor esperado ponderado / (1 + retorno objetivo)
EV = sum(s['prob'] * s['price'] for s in ITEMS) / 100            # 107.5
ZONES = [(n, round(EV / (1 + r)), c) for n, r, c in (('A', .09, G.BLUE), ('B', .17, G.SAGE), ('C', .27, G.TURQ))]

d0 = datetime.date(2026, 1, 5)
DATES = [(d0 + datetime.timedelta(weeks=i)).isoformat() for i in range(48)]
PX = [round(100 + 8 * math.sin(i / 6) + i * .18 + 2 * math.sin(i * 1.7), 2) for i in range(48)]
SMA = [None] * 9 + [round(sum(PX[i - 9:i + 1]) / 10, 2) for i in range(9, 48)]
RSI = [round(50 + 22 * math.sin(i / 4) + 6 * math.sin(i * 1.3), 1) for i in range(48)]
Q = ['T1-25', 'T2-25', 'T3-25', 'T4-25', 'T1-26', 'T2-26']
MULT_X = ['2021', '2022', '2023', '2024', '2025', '2026']
RISKS = [dict(name=f'Riesgo {i}', p=p, i=im) for i, (p, im) in enumerate([(4, 4), (3, 5), (2, 3), (5, 2), (1, 1)], 1)]

# ------------------------------------------------------------------ catalogo: nombre, funcion, titulo, svg, ancho (px de salida), half?
def S(f, *a, **k): return f(*a, **k)

CHARTS = [
 dict(name='donut', fn=G.donut, title='Dona de mezcla de ventas', half=True,
      svg=G.donut([('Segmento A', 600), ('Segmento B', 300), ('Segmento C', 100)], '1,000', 'EJEMPLO ventas US$ m')),
 dict(name='hbars', fn=G.hbars, title='Barras horizontales (crecimiento por segmento)', half=True,
      svg=G.hbars([('Segmento A', 12.0), ('Segmento B', 5.0), ('Segmento C', 1.5)], h=62, unit='%', dec=1, label_w=118)),
 dict(name='combo_fcf', fn=G.combo_fcf, title='Ventas (barras) + flujo libre (linea) con CAPEX/ventas', half=True,
      svg=G.combo_fcf(['2021', '2022', '2023', '2024', '2025', '2026E'], [120000, 140000, 170000, 200000, 240000, 280000], [62000, 68000, 85000, 100000, 130000, 160000], [4.1, 4.5, 5.2, 6.0, 7.1, 8.3])),
 dict(name='stacked_cum', fn=G.stacked_cum, title='FCF acumulado como % de la capitalizacion', half=True,
      svg=G.stacked_cum(['A1', 'A2', 'A3', 'A4', 'A5', 'A6'], [900, 1000, 1100, 1250, 1400, 1550], 100000)),
 dict(name='multi_line', fn=G.multi_line, title='Multiples historicos (P/U) con mediana', half=False,
      svg=G.multi_line(MULT_X, [('EJEMPLO', [18, 22, 30, 26, 24, 27], G.BLUE, 1.6), ('Par 1', [15, 19, 21, 22, 20, 23], G.CORAL, 1.2), ('Par 2', [12, 14, 16, None, 70, 17], G.SAGE, 1.2)], ymax=40, ytick=10, hline=22.5, hline_label='Mediana EJEMPLO')),
 dict(name='price_chart', fn=G.price_chart, title='Precio con lineas objetivo, banda (SMA) y marcas de eventos', half=False,
      svg=G.price_chart(DATES, PX, lines=[('Consenso', 118, G.TEAL), ('Mi PO', PO, G.CORAL)], w=540, h=150, ymin=80, ymax=130,
                        bands=[('SMA10', SMA, G.NAVY)], marks=[(DATES[12], 'Resultados T4', G.CORAL), (DATES[26], 'Producto nuevo', G.TEAL), (DATES[38], 'Guia', G.RED)])),
 dict(name='rsi_chart', fn=G.rsi_chart, title='RSI14 (Wilder) con bandas 30/50/70', half=False, svg=G.rsi_chart(DATES, RSI)),
 dict(name='scen_bars', fn=G.scen_bars, title='Escenarios bajista / base / alcista a 12 meses', half=True, svg=G.scen_bars()),
 dict(name='risk_matrix', fn=G.risk_matrix, title='Matriz probabilidad x impacto de riesgos', half=True, svg=G.risk_matrix(RISKS)),
 dict(name='spark_bars', fn=G.spark_bars, title='Barras trimestrales (spark_bars)', half=True,
      svg=G.spark_bars([21000, 23500, 22800, 26100, 27900, 30400], Q, color=G.BLUE, dec=1, div=1000, unit=' mil M')),
 dict(name='rev_oi_chart', fn=G.rev_oi_chart, title='Ventas y utilidad operativa con margen operativo', half=True,
      svg=G.rev_oi_chart(['2022', '2023', '2024', '2025', '2026E'], [60000, 72000, 85000, 99000, 112000], [9000, 12500, 16000, 20500, 24000], [15.0, 17.4, 18.8, 20.7, 21.4])),
 dict(name='zone_chart', fn=G.zone_chart, title='Grafica de zonas de entrada (estandar de todos los reportes)', half=True,
      svg=G.zone_chart(ZONES, [('Hoy', PRICE, G.RED, -3), ('PO base', PO, G.BLUE, -3), ('Bajista', 70, G.CORAL, -3), ('Alcista', 140, G.TEAL, -3)], lo=60, hi=150)),
 dict(name='ratings_svg', fn=G.ratings_svg, title='Distribucion de recomendaciones de analistas', half=True,
      svg=G.ratings_svg(dict(strong_buy=5, buy=5, hold=8, sell=1, strong_sell=1))),
]
# zone_chart: lo/hi manuales para que la franja se vea. Etiquetas Bajista/Alcista (70/140) quedan fuera de [60,150]? No: dentro.

# ------------------------------------------------------------------ SVG standalone
FONT_B64 = G.FONT
STYLE = ("@font-face{font-family:Plex;src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 700}"
         "text{font-family:Plex,'IBM Plex Sans',Arial,sans-serif}") % FONT_B64

def standalone(svg, scale=3.0):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg); w, h = float(m.group(1)), float(m.group(2))
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w*scale:g}" height="{h*scale:g}" font-family="Plex, \'IBM Plex Sans\', Arial, sans-serif">'
            f'<style>{STYLE}</style><rect width="100%" height="100%" fill="#fff"/>')
    body = svg[svg.index('>') + 1:]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + head + body, int(w * scale), int(h * scale)

def chrome_shot(url, out, w, h, scale=1):
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--force-device-scale-factor={scale}', f'--screenshot={out}', f'--window-size={w},{h}', url]
    try: subprocess.run(cmd, check=True, capture_output=True, timeout=90)
    except Exception as ex: print('  chrome fallo:', out.name, ex); return False
    return out.exists()

# ------------------------------------------------------------------ componentes HTML
SENS = G.tbl(['UPA \\ P/U', '16x', '18x', '20x', '22x', '24x'],
             [[f'{e:.2f}'] + [f'US${e*m:,.0f}' if (e, m) != (5.5, 20) else '<span class="hl">US$110</span>' for m in (16, 18, 20, 22, 24)] for e in (4.5, 5.0, 5.5, 6.0, 6.5)], 'sens')
TBL_HL = G.tbl(['Zona', 'Precio', 'Retorno base'], [[f'Tramo {n}', G.usd(p), f'{(PO/p-1)*100:+.0f}%'] for n, p, _ in ZONES], '', hl_row=1)
COMPONENTS = [
 ('tbl_sens', "tbl(head, rows, 'sens')  -  tabla de sensibilidad (centrada; 1a columna sombreada; celda base con &lt;span class=\"hl\"&gt;)", SENS),
 ('tbl_hlrow', "tbl(head, rows, '', hl_row=1)  -  fila con class=\"hlrow\" (OJO: make_css() NO define .hlrow; sin CSS extra no se ve resaltada). Aqui se muestra con CSS auxiliar de la galeria.", TBL_HL),
 ('kpis', 'div.kpis  -  franja de KPIs de portada', '<div class="kpis"><span><b>PO 12m:</b> US$110</span><span><b>Potencial:</b> +10.0%</span><span><b>Capitalizacion:</b> US$100.0 mil M</span><span><b>Precio:</b> US$100.00</span></div>'),
 ('callout', 'div.callout  -  caja con borde izquierdo teal', '<div class="callout"><b>PO 12 meses (base propio): US$110.</b> UPA 5.50 x 20x. EJEMPLO.</div>'),
 ('verdict', 'div.verdict  -  veredicto / decision (fondo teal)', '<div class="verdict"><b>Decision: ESPERAR (EJEMPLO).</b> Ningun movimiento ejecutado.</div>'),
 ('contact', 'div.contact  -  banda de marca/contacto (3 columnas)', '<div class="contact"><div><b>Singular Research</b><br>Elaborado con IA personal</div><div><b>Alcance</b><br>EJEMPLO</div><div><b>Fecha de corte</b><br>2026-12-09</div></div>'),
 ('panel', 'div.panel  -  panel gris redondeado con h2 y lista', '<div class="panel"><h2 class="teal">Tesis de inversion</h2><ol><li>EJEMPLO tesis 1</li><li>EJEMPLO tesis 2</li><li>EJEMPLO tesis 3</li></ol></div>'),
]
EXTRA_CSS = "tr.hlrow td{background:#D5EFEB!important;font-weight:700}"   # solo para la galeria; NO existe en motor

def sig(fn): return f'{fn.__name__}{inspect.signature(fn)}'
def e(x): return G.e(x)

def build():
    css = G.make_css()
    html = [f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Galeria de graficas — EJEMPLO</title><style>{css}{EXTRA_CSS}'
            'body{background:#eef1f4;padding:20px}.gal{max-width:640pt;margin:0 auto}.card{background:#fff;border:.5pt solid #ccd;border-radius:6pt;padding:8pt 10pt;margin:0 0 12pt}'
            '.card h3{margin:0 0 2pt;font-size:10pt;color:#006A7C}.card code{display:block;font-size:6.2pt;color:#444;background:#F4F6F8;padding:2pt 4pt;margin:2pt 0 5pt;word-break:break-all;font-family:Consolas,monospace}'
            '.ej{display:inline-block;background:#E07C44;color:#fff;font-size:6pt;padding:1pt 5pt;border-radius:6pt;margin-left:6pt}h1{font-size:18pt}.page-note{font-size:7pt;color:#555}'
            '.card .h{font-size:6pt;color:#666}</style></head><body><div class="gal"><h1>Galeria de graficas <span class="ej">EJEMPLO — datos ficticios</span></h1>'
            '<p class="page-note">Generada por graficas/galeria.py desde motor/gbm_lib.py. Las graficas de media columna se muestran envueltas en 250pt, como en los reportes.</p>']
    for c in CHARTS:
        svg_s, w, h = standalone(c['svg'])
        (SVG_DIR / f"{c['name']}.svg").write_text(svg_s, encoding='utf-8')
        body = f'<div style="width:250pt">{c["svg"]}</div>' if c['half'] else c['svg']
        html.append(f'<div class="card" id="{c["name"]}"><h3>{e(c["title"])} <span class="ej">EJEMPLO</span></h3><code>{e(sig(c["fn"]))}</code>{body}<div class="h">svg/{c["name"]}.svg · png/{c["name"]}.png</div></div>')
        c['wh'] = (w, h)
    comp = []
    for nm, desc, frag in COMPONENTS:
        comp.append(f'<div class="card" id="{nm}"><h3>{e(nm)} <span class="ej">EJEMPLO</span></h3><code>{desc if "&lt;" in desc else e(desc)}</code><div style="width:420pt;font-size:7pt">{frag}</div></div>')
    html += comp + ['</div></body></html>']
    (HERE / 'galeria.html').write_text(''.join(html), encoding='utf-8')
    # pagina de componentes sola para PNG
    for nm, desc, frag in COMPONENTS:
        (HERE / f'_comp_{nm}.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{css}{EXTRA_CSS}body{{padding:12pt;width:440pt}}</style>{frag}', encoding='utf-8')

def render(png=True):
    if not png: return
    for c in CHARTS:
        w, h = c['wh']; out = PNG_DIR / f"{c['name']}.png"
        chrome_shot((SVG_DIR / f"{c['name']}.svg").as_uri(), out, w, h, 1)
    for nm, _, _ in COMPONENTS:
        f = HERE / f'_comp_{nm}.html'
        chrome_shot(f.as_uri(), PNG_DIR / f'{nm}.png', 640, 260, 2)
        f.unlink()
    chrome_shot((HERE / 'galeria.html').as_uri(), PNG_DIR / '_galeria_completa.png', 900, 4700, 1)

if __name__ == '__main__':
    build(); render('--no-png' not in sys.argv)
    for f in HERE.glob('_comp_*.html'): f.unlink()
    print('ok:', len(CHARTS), 'graficas,', len(COMPONENTS), 'componentes ->', HERE)
