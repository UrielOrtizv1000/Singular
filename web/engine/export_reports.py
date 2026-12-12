"""Exporta los reportes del motor de la bóveda al contrato `report.json` de Singular.

Entrada (por reporte): `data/<tk>_input.json` (cifras del motor), `data/<TK>_chart.json` (precios de Yahoo)
y el HTML renderizado (`render/<TK>_gbm_<fecha>.html`), de donde salen los 73 bloques de texto y las tablas.

Uso:  python -I export_reports.py [RAIZ_MOTOR] [CARPETA_SALIDA]
Reglas: las cifras solo van en `data`; lo que el motor no tiene se escribe `null` (nunca se inventa ni se rellena).
"""
import json, re, statistics, sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'C:/Users/vlaweirna/Desktop/Vboveda/06 Sistema/Scripts/reporte_fundamental')
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / 'reports'

# (ticker, carpeta del motor, archivo de datos, fecha, modo, versión, cambio frente a la versión previa)
REPORTES = [
    ('NVDA', 'nvda_2026-12-09', 'nvda', '2026-12-09', 'actualizar', '2', None),
    ('NVDA', 'nvda_2026-12-10', 'nvda', '2026-12-10', 'actualizar', '3',
     'Precio a US$126.31 intradía: la zona de compra A queda alcanzada tras el 10-Q; el plan por tramos llega hasta 8% con el aporte de US$505.'),
    ('GOOG', 'goog_2026-12-10', 'goog', '2026-12-10', 'mantener', '1', None),
    ('UBER', 'uber_2026-12-10', 'uber', '2026-12-10', 'mantener', '1', None),
    ('NFLX', 'nflx_2026-12-10', 'nflx', '2026-12-10', 'mantener', '1', None),
    ('MELI', 'meli_2026-12-09', 'meli', '2026-12-09', 'mantener', '1', None),
    ('AAPL', 'aapl_2026-12-09', 'aapl', '2026-12-09', 'esperar', '1', None),
    ('NVDA', 'nvda_2026-12-11', 'nvda', '2026-12-11', 'actualizar', '4',
     'NVDA ya está en cartera (tramos A y B cubiertos); MANTENER, sin agregar hasta el informe del comité.'),
    ('GOOG', 'goog_2026-12-11', 'goog', '2026-12-11', 'mantener', '2', 'Cierre del 12-11; zonas de compra A–D definidas con condiciones de flujo libre.'),
    ('UBER', 'uber_2026-12-11', 'uber', '2026-12-11', 'mantener', '2', 'El precio cruzó la zona A y aún no llega a la B: sin compra.'),
    ('NFLX', 'nflx_2026-12-11', 'nflx', '2026-12-11', 'mantener', '2', 'Cierre del 12-11; el peso rebasa el máximo por posición.'),
    ('MELI', 'meli_2026-12-11', 'meli', '2026-12-11', 'mantener', '2', 'Escalera de recorte propuesta; bloques de datos calculados.'),
    ('AAPL', 'aapl_2026-12-11', 'aapl', '2026-12-11', 'esperar', '2', 'ESPERAR; sección de AAPL como 8.ª posición y rotaciones.'),
    ('ADBE', 'adbe_2026-12-11', 'adbe', '2026-12-11', 'esperar', '1', None),
]
SECTOR = {'NVDA': 'Semiconductores', 'GOOG': 'Internet y nube', 'UBER': 'Movilidad y entrega', 'NFLX': 'Entretenimiento',
          'MELI': 'Comercio electrónico y fintech', 'AAPL': 'Hardware de consumo y servicios', 'ADBE': 'Software'}

# Catálogo de bloques: página -> [(clave, visual)] (espejo de frontend/src/core/blocks.js, solo lo que necesita el exportador)
LEGACY = [False]
CAT = json.loads((Path(__file__).parent / 'catalogo_bloques.json').read_text(encoding='utf-8'))


# ───────────────────────── HTML → bloques ─────────────────────────
class Conv(HTMLParser):
    """Convierte un fragmento HTML a {titulo, parrafos(markdown), tablas}. Ignora svg y contenedores."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titulo = None; self.md = []; self.tablas = []
        self._buf = None; self._skip = 0; self._h = None
        self._li = None; self._list = None; self._tbl = None; self._row = None; self._cell = None; self._in_head = False
        self._cell_b = False

    def _out(self, s):
        s = re.sub(r'\s+', ' ', s).strip()
        return s

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('svg', 'style', 'script'): self._skip += 1; return
        if self._skip: return
        if tag in ('h1', 'h2', 'h3'): self._h = []
        elif tag == 'p' and self._tbl is None: self._buf = []
        elif tag in ('ul', 'ol'): self._list = {'tipo': tag, 'items': []}
        elif tag == 'li': self._li = []
        elif tag == 'table': self._tbl = {'columnas': [], 'filas': []}
        elif tag == 'thead': self._in_head = True
        elif tag == 'tr' and self._tbl is not None: self._row = []
        elif tag in ('td', 'th') and self._tbl is not None: self._cell = []
        elif tag in ('b', 'strong'): self._emit('**')
        elif tag in ('i', 'em'): self._emit('*')
        elif tag == 'div' and 'verdict' in (a.get('class') or ''): self._buf = []
        elif tag == 'br': self._emit(' ')

    def _target(self):
        if self._cell is not None: return self._cell
        if self._li is not None: return self._li
        if self._h is not None: return self._h
        if self._buf is not None: return self._buf
        return None

    def _emit(self, s):
        t = self._target()
        if t is None: return
        if self._cell is not None and s in ('**', '*'): return  # sin formato dentro de celdas
        if self._h is not None and s in ('**', '*'): return
        t.append(s)

    def handle_data(self, data):
        if self._skip: return
        t = self._target()
        if t is not None: t.append(data)

    def handle_endtag(self, tag):
        if tag in ('svg', 'style', 'script'):
            self._skip = max(0, self._skip - 1); return
        if self._skip: return
        if tag in ('h1', 'h2', 'h3') and self._h is not None:
            txt = self._out(''.join(self._h)); self._h = None
            if txt and self.titulo is None: self.titulo = txt
        elif tag in ('b', 'strong'): self._emit('**')
        elif tag in ('i', 'em'): self._emit('*')
        elif tag == 'li' and self._li is not None:
            txt = self._fix(self._out(''.join(self._li))); self._li = None
            if txt and self._list is not None: self._list['items'].append(txt)
        elif tag in ('ul', 'ol') and self._list is not None:
            if self._list['items']: self.md.append(self._list)
            self._list = None
        elif tag in ('p', 'div') and self._buf is not None and self._tbl is None:
            txt = self._fix(self._out(''.join(self._buf))); self._buf = None
            if txt: self.md.append({'tipo': 'p', 'texto': txt})
        elif tag in ('td', 'th') and self._cell is not None:
            self._row.append(self._out(''.join(self._cell))); self._cell = None
        elif tag == 'tr' and self._row is not None:
            if self._in_head and not self._tbl['columnas']: self._tbl['columnas'] = self._row
            elif self._row: self._tbl['filas'].append(self._row)
            self._row = None
        elif tag == 'thead': self._in_head = False
        elif tag == 'table' and self._tbl is not None:
            if not self._tbl['columnas'] and self._tbl['filas']:
                self._tbl['columnas'] = self._tbl['filas'].pop(0)
            if self._tbl['filas']: self.tablas.append(self._tbl)
            self._tbl = None

    @staticmethod
    def _fix(s):
        s = re.sub(r'\*\*\s*\*\*', '', s)                     # negritas vacías
        s = re.sub(r'\*\*([^*]+?)(\s+)\*\*', r'**\1**\2', s)    # espacio antes del cierre
        s = re.sub(r'\*\*(\s+)([^*]+?)\*\*', r'\1**\2**', s)    # espacio después de la apertura
        return s.strip()


def extraer_bloques(html):
    """-> {pagina: {nombre: {titulo, md:[...], tablas:[...]}}}"""
    out = {}
    secciones = [(m.start(), int(m.group(1))) for m in re.finditer(r'<section class="page p(\d)"', html)]
    marcas = [(m.start(), m.group(1), m.end()) for m in re.finditer(r'<!--b:([a-z_0-9]+)-->', html)]
    for k, (ini, nombre, fin_marca) in enumerate(marcas):
        pag = max((n for (pos, n) in secciones if pos <= ini), default=None)
        cortes = [x for x in (html.find('<!--b:', fin_marca), html.find('</section>', fin_marca), html.find('<footer', fin_marca)) if x > 0]
        trozo = html[fin_marca:min(cortes)] if cortes else html[fin_marca:]
        c = Conv(); c.feed(trozo); c.close()
        out.setdefault(pag, {})[nombre] = {'titulo': c.titulo, 'md': c.md, 'tablas': c.tablas}
    return out


ALIAS = {'mapa_entrada': ['mapa de precios'], 'vientos': ['vientos de cola'], 'recompras_deuda': ['dilucion y retorno de capital'], 'puente_flujo': ['puente de flujo', 'del flujo operativo al flujo libre']}


def _norm(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]+', ' ', t).strip()


def extraer_bloques_legacy(html):
    """Plantilla anterior (sin marcas <!--b:-->): empareja cada encabezado h2/h3 con el bloque del catálogo de su página por similitud de título."""
    import difflib
    out = {}
    secs = [(m.start(), int(m.group(1))) for m in re.finditer(r'<section class="page p(\d)"', html)]
    secs.append((len(html), 99))
    for (ini, n), (fin, _) in zip(secs, secs[1:]):
        cuerpo = html[ini:fin]
        pag = next(p for p in CAT if p['n'] == n)
        cat = {c: _norm(t) for c, t, v in pag['bloques']}
        partes = re.split(r'(?=<h[23][ >])', cuerpo)
        usados = {}
        for k, trozo in enumerate(partes):
            c = Conv(); c.feed(trozo); c.close()
            if k == 0:
                hero = re.search(r'<p class="hero">(.*?)</p>', trozo, re.S)
                if hero and n == 1:
                    usados['titular'] = {'titulo': 'Titular', 'md': [{'tipo': 'p', 'texto': Conv._fix(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', hero.group(1))).strip())}], 'tablas': []}
                continue
            if not c.titulo: continue
            nt = _norm(c.titulo)
            mejor, sc = None, 0.0
            for clave_a, prefijos in ALIAS.items():
                if clave_a in cat and clave_a not in usados and any(nt.startswith(x) for x in prefijos):
                    mejor, sc = clave_a, 1.0
            for clave, tn in (cat.items() if mejor is None else ()):
                if clave in usados: continue
                r_ = difflib.SequenceMatcher(None, nt, tn).ratio()
                if tn and (tn in nt or nt in tn): r_ = max(r_, 0.8)
                if r_ > sc: mejor, sc = clave, r_
            if mejor and sc >= 0.55:
                usados[mejor] = {'titulo': c.titulo, 'md': c.md, 'tablas': c.tablas}
        for v in re.findall(r'<div class="verdict">(.*?)</div>', cuerpo, re.S):
            txt = Conv._fix(re.sub(r'\s+', ' ', re.sub(r'</?(b|strong)>', '**', re.sub(r'<(?!/?(?:b|strong)>)[^>]+>', '', v))).strip())
            clave = 'accion_sugerida' if n == 1 else 'decision' if n == 8 else None
            if clave and clave not in usados:
                usados[clave] = {'titulo': dict((c_, t) for c_, t, _ in pag['bloques']).get(clave), 'md': [{'tipo': 'p', 'texto': txt}], 'tablas': []}
        out[n] = usados
    return out


def subtitulos(html):
    return [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip() for t in re.findall(r'<div class="subtitle">(.*?)</div>', html, flags=re.S)]


# ───────────────────────── utilidades de datos ─────────────────────────
def r(x, n=2):
    return None if x is None else round(float(x), n)


def num(x):
    try:
        v = float(x)
        return None if v != v else v
    except (TypeError, ValueError):
        return None


def parse_num(s):
    """'US$1,598' / '+26.7%' / '15.4x' / '1,234' -> float | None"""
    if s is None: return None
    m = re.search(r'-?[\d][\d,]*\.?\d*', str(s).replace('−', '-'))
    if not m: return None
    try: return float(m.group(0).replace(',', ''))
    except ValueError: return None


def serie_precios(ruta, dias=252):
    d = json.loads(Path(ruta).read_text(encoding='utf-8'))['chart']['result'][0]
    ts = d['timestamp']; cl = d['indicators']['quote'][0]['close']
    pts = []
    for t, c in zip(ts, cl):
        if c is None: continue
        pts.append({'f': datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%d'), 'c': round(c, 2)})
    return pts[-dias:]


def ciclo_fiscal(k):
    k = str(k)
    m = re.match(r'(?:FY)?(\d{4})$', k)
    return ('FY' + m.group(1)[2:]) if m else k


def calcular(d, extra):
    """Mapea el JSON del motor al bloque `data` del contrato."""
    meta = d['meta']; mk = d['market']; tc = d['technical']; fin = d['financials']
    fecha = meta.get('cutoff') or meta.get('report_date')
    precio = num(mk.get('price')); sc = d['scenarios']
    fuente_mkt = 'Yahoo Finance (gráfica diaria) y S&P Global vía StockAnalysis'

    # —— mercado ——
    cons = mk.get('consensus') or {}
    rt = cons.get('ratings') or {}
    etiquetas = [('strong_buy', 'Compra fuerte'), ('buy', 'Compra'), ('hold', 'Mantener'), ('sell', 'Venta'), ('strong_sell', 'Venta fuerte')]
    dist = [{'etiqueta': t, 'n': num(rt.get(k))} for k, t in etiquetas if k in rt] if isinstance(rt, dict) else []
    if not dist and cons.get('rating'):
        dist = []
    deuda_neta = mk.get('net_debt_m', mk.get('net_debt_co_m'))
    if deuda_neta is None and mk.get('net_cash_m') is not None: deuda_neta = -mk['net_cash_m']
    beta = None
    for k in ('beta_2y',):
        if mk.get(k) is not None: beta = mk[k]
    for k in ('beta_spy',):
        if beta is None and isinstance(mk.get(k), list) and mk[k]: beta = mk[k][0]
    serie = serie_precios(extra['chart'])
    market = {'fuente': fuente_mkt, 'fecha': fecha, 'origen': 'mercado', 'precio': r(precio), 'fecha_precio': fecha,
              'acciones_m': num(mk.get('shares_m')), 'capitalizacion_m': num(mk.get('market_cap_m')), 'deuda_neta_m': num(deuda_neta),
              'beta': r(beta), 'min52': num(tc.get('lo52')), 'max52': num(tc.get('hi52')), 'volumen_m': num(mk.get('avg_vol_3m_m')),
              'serie': serie,
              'consenso': {'fuente': cons.get('src') or 'S&P Global Market Intelligence vía StockAnalysis', 'fecha': fecha, 'origen': 'consenso',
                           'objetivo_promedio': num(cons.get('pt_mean')), 'mediana': num(cons.get('pt_median')), 'minimo': num(cons.get('pt_low')),
                           'maximo': num(cons.get('pt_high')), 'analistas': num(cons.get('n')), 'distribucion': dist}}

    # —— técnico ——
    s = tc.get('series') or {}
    fechas = s.get('dates') or []
    tech_serie = [{'f': fechas[i], 'c': r(s['price'][i]), 'sma50': r(s['sma50'][i]), 'sma200': r(s['sma200'][i]), 'rsi': r(s['rsi14'][i], 1)} for i in range(len(fechas))]
    technical = {'fuente': 'Yahoo Finance (gráfica diaria); cálculo propio', 'fecha': fecha, 'origen': 'calculo', 'sma50': num(tc.get('sma50')),
                 'sma200': num(tc.get('sma200')), 'rsi14': num(tc.get('rsi14')), 'serie': tech_serie}

    # —— financieros ——
    FY = fin.get('FY') or {}
    anual = []
    for k, v in FY.items():
        ventas = num(v.get('rev')); fcf = num(v.get('fcf'))
        if fcf is None and v.get('cfo') is not None and v.get('capex') is not None: fcf = v['cfo'] - abs(v['capex'])
        anual.append({'periodo': ciclo_fiscal(k), 'ventas': r(ventas / 1000 if ventas is not None else None, 1), 'fcf': r(fcf / 1000 if fcf is not None else None, 1)})
    anual = anual[-7:]
    trimestral = []
    for k, v in (fin.get('Q') or {}).items():
        rev = num(v.get('rev')); mo = num(v.get('om'))
        mop = mo / 100 if mo is not None else (num(v.get('oi')) / rev if rev and v.get('oi') is not None else None)
        trimestral.append({'periodo': k, 'ventas': r(rev / 1000 if rev is not None else None, 1), 'margen_op': r(mop, 3)})
    trimestral = [t for t in trimestral if re.search(r'(?:25|26|FY2[67])$', t['periodo'])] [-6:] if trimestral else []
    mezcla, crec = [], []
    for k in ('REV', 'CAT', 'REG', 'SEG'):
        seg = fin.get(k)
        if isinstance(seg, dict):
            for et, val in seg.items():
                if et.lower().startswith('cobertura'): continue
                if isinstance(val, list) and len(val) >= 2 and val[0] and val[1] is not None:
                    prev, cur = (val[1], val[0]) if k == 'CAT' else (val[0], val[1])  # CAT guarda [actual, previo]
                    mezcla.append({'etiqueta': et, 'valor': r(cur / 1000, 1)}); crec.append({'etiqueta': et, 'valor': r(cur / prev - 1, 3)})
            if mezcla: break
    cum, acu = 0.0, []
    cap = num(mk.get('market_cap_m'))
    for a in anual[-5:]:
        if a['fcf'] is not None and cap:
            cum += a['fcf'] * 1000; acu.append({'periodo': a['periodo'], 'pct': r(cum / cap, 3)})
        else:
            acu.append({'periodo': a['periodo'], 'pct': None})
    financials = {'fuente': 'Filings 10-K/10-Q y comunicados 8-K (SEC) vía motor propio', 'fecha': fecha, 'origen': 'declarado', 'anual': anual,
                  'trimestral': trimestral, 'mezcla_periodo': 'Último trimestre reportado' if mezcla else '', 'mezcla': mezcla, 'crecimiento': crec,
                  'fcf_acumulado': acu, 'bandera': extra.get('bandera', 'estable')}

    # —— historial de P/U ——
    h = d['history']
    labels = h.get('days') or h.get('fy_ends') or h.get('years') or []
    emp = None; pares = None; nombre_pares = 'Mediana de pares'
    tk = meta['ticker']
    if isinstance(h.get('pe'), dict):
        emp = h['pe'].get(tk)
        otros = [v for k, v in h['pe'].items() if k != tk]
        pares = [statistics.median([x for x in col if x is not None]) if any(x is not None for x in col) else None for col in zip(*otros)] if otros else None
        nombre_pares = 'Mediana de ' + ', '.join(k for k in h['pe'] if k != tk)
    else:
        for k, v in h.items():
            if k.startswith('pe_') and k.lower() in ('pe_' + tk.lower(), 'pe_apple') and isinstance(v, list): emp = v
        pp = h.get('pe_peers')
        if isinstance(pp, dict) and pp:
            pares = [statistics.median([x for x in col if x is not None]) if any(x is not None for x in col) else None for col in zip(*pp.values())]
            nombre_pares = 'Mediana de ' + ', '.join(pp)
    pe_series = []
    for i, lab in enumerate(labels):
        lab = str(lab)
        if re.match(r'\d{4}-\d{2}-\d{2}', lab): lab = lab[:4]
        pe_series.append({'periodo': lab, 'empresa': r(emp[i], 1) if emp and i < len(emp) else None,
                          'pares': r(pares[i], 1) if pares and i < len(pares) else None})
    history = {'fuente': 'Precio al cierre / UPA GAAP anual; cálculo propio', 'fecha': fecha, 'origen': 'calculo', 'nombre_pares': nombre_pares, 'pe_series': pe_series}

    # —— escenarios ——
    items = sc['items']
    nombres = {'bajista': 'bajista', 'base': 'base', 'alcista': 'alcista'}
    casos = []
    for it in items:
        n = nombres.get(it['name'].lower())
        if not n: continue
        casos.append({'caso': n, 'prob': r(it['prob'] / 100, 2), 'ventas_mm': r(it['rev'] / 1000, 1) if it.get('rev') is not None else None,
                      'upa': r(it['eps']), 'multiplo': it['multiple'], 'precio': r(it['price']), 'supuestos': it.get('assumption') or ''})
    base = next(c for c in casos if c['caso'] == 'base')
    po = num(mk.get('po')) or base['precio']
    upa_base = num(mk.get('po_eps')) or base['upa']; mult_base = num(mk.get('po_mult')) or base['multiplo']
    pot = (num(mk.get('po_potential_pct')) / 100) if mk.get('po_potential_pct') is not None else (po / precio - 1)
    upas = [{'etiqueta': 'Caso bajista (propio)', 'valor': next(c['upa'] for c in casos if c['caso'] == 'bajista'), 'origen': 'estimacion'},
            {'etiqueta': 'Caso base (propio)', 'valor': base['upa'], 'origen': 'estimacion'},
            {'etiqueta': 'Caso alcista (propio)', 'valor': next(c['upa'] for c in casos if c['caso'] == 'alcista'), 'origen': 'estimacion'}]
    for k, et in (('fy27_eps', 'Consenso FY27'), ('fy27_eps_ng', 'Consenso FY27'), ('fy28_eps', 'Consenso FY28'), ('fy28_eps_ng', 'Consenso FY28')):
        if num(cons.get(k)) is not None and not any(u['etiqueta'] == et for u in upas):
            upas.append({'etiqueta': et, 'valor': r(cons[k]), 'origen': 'consenso'})
    paso = 2 if mult_base <= 24 else 5 if mult_base <= 60 else 10
    centro = int(round(mult_base / paso) * paso)
    multiplos = sorted({max(paso, centro + paso * i) for i in range(-3, 4)})
    inversa = sorted({max(paso, centro + paso * i) for i in range(-4, 3)})
    scenarios = {'fuente': 'Modelo propio (UPA × múltiplo)', 'fecha': fecha, 'origen': 'estimacion', 'po': r(po), 'potencial': r(pot, 4), 'upa_base': r(upa_base),
                 'multiplo_base': mult_base, 'horizonte': '12 meses', 'casos': casos, 'sensibilidad': {'upas': upas, 'multiplos': multiplos},
                 'multiplos_inversa': inversa, 'riesgos': extra['riesgos']}

    # —— puntaje ——
    filas = []
    for i, it in enumerate(d['score']['items']):
        crit, evid, pts, mx = it[0], it[1], it[2], it[3]
        filas.append({'bloque': 'Calidad' if i < 4 else 'Descuento', 'criterio': crit, 'evidencia': evid, 'puntos': num(pts), 'max': int(mx)})
    score = {'fuente': 'Conviction Score, método vigente 2026-12-04', 'fecha': fecha, 'origen': 'calculo', 'filas': filas}

    portfolio = {'fuente': 'Captura de GBM y plan vigente de la bóveda', 'fecha': fecha, 'origen': 'declarado', 'max_acciones': 7,
                 'acciones_actuales': 6, 'posicion_maxima_pct': extra.get('pos_max')}
    return {'meta': {'motor': 'vboveda-gbm v2.3 (plantilla)', 'generado': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'moneda': 'USD'},
            'market': market, 'technical': technical, 'financials': financials, 'history': history, 'scenarios': scenarios,
            'entry': {'fuente': 'Plan de posición de la bóveda', 'fecha': fecha, 'origen': 'estimacion', 'tramos': extra['tramos']},
            'score': score, 'portfolio': portfolio}


# ───────────────────────── derivados del HTML ─────────────────────────
def riesgos_desde_tabla(bl):
    t = (bl.get('mapa_riesgos') or {}).get('tablas') or []
    out = []
    if not t: return out
    cols = [c.lower() for c in t[0]['columnas']]
    try:
        ir = next(i for i, c in enumerate(cols) if 'riesgo' in c); ip = cols.index('p'); ii = cols.index('i')
        isg = next(i for i, c in enumerate(cols) if 'señal' in c or 'umbral' in c)
    except (StopIteration, ValueError):
        return out
    for n, f in enumerate(t[0]['filas'], 1):
        p, i = parse_num(f[ip]), parse_num(f[ii])
        if p is None or i is None: continue
        out.append({'n': n, 'riesgo': f[ir], 'p': int(p), 'i': int(i), 'senal': f[isg]})
    return out


def tramos_desde_tabla(bl, precio):
    t = (bl.get('mapa_entrada') or {}).get('tablas') or []
    if not t: return []
    filas = []
    for f in t[0]['filas']:
        nombre = f[0]
        if nombre.lower().startswith('hoy') or nombre.lower().startswith('ahora') or len(f) < 2: continue
        resto = ' '.join(f[1:])
        px = [parse_num(x) for x in re.findall(r'US\$\s?[\d,]+(?:\.\d+)?', resto)] or [parse_num(f[1])]
        px = [p for p in px if p]
        if not px: continue
        rango = re.search(r'(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)', nombre)
        pct = re.search(r'\((\d+(?:\.\d+)?)\s*%\)', nombre)
        letra = re.search(r'(?:Tramo|Zona)\s*([ABC])\b', nombre, re.I)
        filas.append({'px': px[0], 'rango': (float(rango.group(1)), float(rango.group(2))) if rango else None,
                      'pct': float(pct.group(1)) / 100 if pct else None, 'letra': letra.group(1).upper() if letra else None, 'texto': nombre})
    tr = []
    for k, f in enumerate(filas[:3]):
        if f['rango']: desde, hasta = min(f['rango']), max(f['rango'])
        else:
            hasta = f['px']; nxt = filas[k + 1]['px'] if k + 1 < len(filas) else None
            desde = nxt if nxt and nxt < hasta else round(hasta * 0.9, 2)
        cond = re.sub(r'\s+', ' ', f['texto'])
        if f['pct'] is not None: cond += f" — {round(f['pct'] * 100)}% de la posición de referencia"
        tr.append({'tramo': f['letra'] or 'ABC'[k], 'desde': r(desde), 'hasta': r(hasta), 'pct_cuenta': None, 'condicion': cond})
    return tr


# Datos que el motor guarda solo dentro del texto/gráfica del reporte (transcritos del propio reporte, con su fuente).
OVERRIDE = {
    'NVDA': {
        'mezcla_periodo': 'T3 FY27 (8-K 2026-11-17)',
        'mezcla': [{'etiqueta': 'Hyperscale', 'valor': 60.0}, {'etiqueta': 'AI Clouds, Industrial y Enterprise', 'valor': 48.0}, {'etiqueta': 'Edge Computing', 'valor': 8.0}],
        'crecimiento': [{'etiqueta': 'Hyperscale', 'valor': 0.71}, {'etiqueta': 'AI Clouds, Industrial y Enterprise', 'valor': 1.95}, {'etiqueta': 'Edge Computing', 'valor': 0.42}],
        'tramos': [
            {'tramo': 'A', 'desde': 115.0, 'hasta': 135.0, 'pct_cuenta': 0.03, 'condicion': 'Llega el aporte y precio ≤ US$135 sin hallazgos nuevos; compuerta del 10-Q cumplida'},
            {'tramo': 'B', 'desde': None, 'hasta': 115.0, 'pct_cuenta': 0.02, 'condicion': 'Informe del comité sin violación material de exportación, o precio ≤ US$115'},
            {'tramo': 'C', 'desde': None, 'hasta': None, 'pct_cuenta': 0.03, 'condicion': 'Resultado T4 FY27 ≥ guía y margen bruto ≥ 71%, sin hallazgo adverso del comité (sin precio fijo)'}],
    },
    'MELI': {
        'tramos': [
            {'tramo': 'A', 'desde': 1173.84, 'hasta': 1320.57, 'pct_cuenta': None, 'condicion': 'Solo si GMV/TPV ≥ 20% y margen > 5%; compra de 5% del valor de la posición'},
            {'tramo': 'B', 'desde': None, 'hasta': 1173.84, 'pct_cuenta': None, 'condicion': 'Cohortes de crédito estables; compra de 8% del valor de la posición'}],
    },
}


def bandera_desde(bl):
    txt = ' '.join(p.get('texto', '') for p in (bl.get('salud_financiera') or {}).get('md', [])).lower()
    m = re.search(r'bandera:\W*(?:\w+\s+){0,2}?(mejorando|deteriorando|estable)', txt[:200])
    if m: return m.group(1)
    for w in ('deteriorando', 'mejorando', 'estable'):
        if w in txt[:120]: return w
    if 'sana' in txt: return 'estable'
    return 'estable'


def pos_max_desde(bl):
    txt = ' '.join(p.get('texto', '') for p in (bl.get('posicion_maxima') or {}).get('md', []))
    m = re.search(r'(?:m[aá]xim[oa]|techo)[^.]*?(\d+(?:\.\d+)?)\s*%', txt, re.I)
    return round(float(m.group(1)) / 100, 3) if m else None


def a_markdown(md):
    out = []
    for n in md:
        if n['tipo'] == 'p': out.append(n['texto'])
        else:
            for k, it in enumerate(n['items'], 1): out.append(f'{k}. {it}' if n['tipo'] == 'ol' else f'- {it}')
        out.append('')
    return '\n'.join(out).strip()


def construir_bloques(bl_pag, data):
    blocks, tablas = {}, {}
    for pag in CAT:
        n = pag['n']
        for clave, titulo_def, visual in pag['bloques']:
            k = f'{n}.{clave}'
            b = (bl_pag.get(n) or {}).get(clave)
            if b is None and visual not in (None, 'tabla'):
                blocks[k] = {'titulo': titulo_def, 'texto': '', 'estado': 'ok'}  # el sitio lo dibuja desde `data`
                continue
            if b is None:
                if LEGACY[0]:
                    blocks[k] = {'titulo': titulo_def, 'texto': '', 'estado': 'n/a',
                                 'motivo': 'este reporte se generó con una plantilla anterior que no incluía este bloque; se rehace en la próxima actualización'}
                continue  # sin marca y sin plantilla anterior: el verificador del sitio lo reportará como faltante
            titulo = b['titulo'] or titulo_def
            md = list(b['md'])
            estado, motivo = 'ok', None
            if md and md[0]['tipo'] == 'p' and md[0]['texto'].lower().startswith('n/a'):
                estado = 'n/a'; motivo = re.sub(r'^n/a:?\s*', '', md[0]['texto'], flags=re.I) or 'sin motivo declarado'; md = md[1:]
            if visual == 'tabla' and b['tablas'] and estado == 'ok':
                t = b['tablas'][0]
                tablas[k] = {'columnas': t['columnas'], 'formatos': ['texto'] * len(t['columnas']), 'filas': t['filas'], 'origen': 'declarado',
                             'fuente': 'Motor de reportes (filings SEC, Yahoo, consenso)', 'fecha': data['market']['fecha_precio']}
                # las notas (p) que acompañan a la tabla pasan al pie de la tabla
                if md: tablas[k]['nota'] = ' '.join(p['texto'] for p in md if p['tipo'] == 'p')[:900]; md = []
            if estado == 'ok' and visual != 'tabla':
                # los bloques con gráfica o cálculo en el sitio conservan solo su lectura narrativa (no tablas duplicadas)
                pass
            blocks[k] = {'titulo': titulo, 'texto': a_markdown(md), 'estado': estado}
            if motivo: blocks[k]['motivo'] = motivo
    return blocks, tablas


import re
_ANON = [
    (r" ?\(13% (?:anual )?declarad[oa](?:, no verificad[oa])?\)", ""),
    (r" al 13% anual declarado", ""),
    (r"; tasa de 13% declarada, no verificada", ""),
    (r"con el 13% declarado de la renta fija de Nu", "con el rendimiento de una renta fija"),
    (r"renta fija de Nu", "ahorro en renta fija"),
    (r"ahorro en Nu", "ahorro"),
    (r"(?<=mantener los US\$504 )en Nu", "en ahorro"),
    (r"hoy está en Nu", "hoy está en ahorro"),
    (r"13% anual(?: declarado)?", "tasa declarada"),
    (r"13% declarado", "tasa declarada"),
    (r"US\$504\.32 en Nu", "US$504.32 en ahorro"),
    (r"US\$504\.32 de Nu", "US$504.32"),
    (r"tus ahorros de Nu", "tus ahorros"),
    (r"ahorros de Nu", "ahorros"),
    (r"(US\$[\d.,]+) de Nu\b", r"\1"),
    (r"\b(en|de|a|desde|con) Nu\b(?! Holdings)", r"\1 ahorro"),
    (r"\bNu\b(?! Holdings)", "ahorro"),
]

def anonimizar(texto):
    """Capa de publicación: quita el nombre de la institución y la tasa del ahorro personal (el repositorio es público)."""
    for a, b in _ANON:
        texto = re.sub(a, b, texto)
    resto = re.findall(r".{30}\bNu\b(?! Holdings).{30}|.{30}13% anual.{30}", texto)
    assert not resto, resto[:3]
    return texto

def exportar(tk, carpeta, pref, fecha, modo, version, cambio):
    base = ROOT / carpeta
    d = json.loads((base / 'data' / f'{pref}_input.json').read_text(encoding='utf-8'))
    html = next((base / 'render').glob(f'{tk}_gbm_{fecha}.html')).read_text(encoding='utf-8')
    LEGACY[0] = '<!--b:' not in html
    bl = extraer_bloques(html) if '<!--b:' in html else extraer_bloques_legacy(html); subs = subtitulos(html)
    flat = {nombre: v for pag in bl.values() for nombre, v in pag.items()}
    m = re.match(r'Perspectiva\s+([^:]+):\s*(.*)', subs[0]) if subs else None
    veredicto = (m.group(1).strip().capitalize() if m else 'Sin dato'); perspectiva = (m.group(2).strip() if m else (subs[0] if subs else ''))
    chart = next((base / 'data').glob(f'{tk}_chart.json'))
    precio = num(d['market']['price'])
    extra = {'chart': chart, 'bandera': bandera_desde(flat), 'riesgos': riesgos_desde_tabla(flat), 'tramos': tramos_desde_tabla(flat, precio), 'pos_max': pos_max_desde(flat)}
    data = calcular(d, extra)
    ov = OVERRIDE.get(tk, {})
    for k in ('mezcla_periodo', 'mezcla', 'crecimiento'):
        if k in ov: data['financials'][k] = ov[k]
    if 'tramos' in ov: data['entry']['tramos'] = ov['tramos']
    if tk == 'MELI':
        g = d['financials'].get('GEO') or []
        data['financials']['mezcla'] = [{'etiqueta': e, 'valor': r(v / 1000, 1)} for e, v in g]
        data['financials']['mezcla_periodo'] = 'Ventas netas por país, 9M 2026'
    blocks, tablas = construir_bloques(bl, data)
    data['tablas'] = tablas
    meta = d['meta']
    rep = {'meta': {'ticker': tk, 'empresa': meta.get('company') or meta.get('name'), 'fecha_corte': fecha, 'modo': modo, 'version': version,
                    'veredicto': veredicto, 'perspectiva': perspectiva, 'sector': SECTOR.get(tk, '')}, 'data': data, 'blocks': blocks}
    if cambio: rep['meta']['cambio'] = cambio
    dest = OUT / f'{tk}_{fecha}'; dest.mkdir(parents=True, exist_ok=True)
    (dest / 'report.json').write_text(anonimizar(json.dumps(rep, ensure_ascii=False, indent=1)), encoding='utf-8')
    return tk, fecha, len(blocks), len(tablas), len(extra['riesgos']), len(extra['tramos'])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for args in REPORTES:
        print(*exportar(*args))
