# -*- coding: utf-8 -*-
"""gbm_model — funciones de datos reutilizables para reportes GBM v2.3 (sin datos de ninguna empresa).
Origen: aapl_2026-12-09/model_aapl.py. Entradas: <data>/{TICKER}_chart.json (Yahoo Chart, 10y, events=div,splits) y
<data>/{TICKER}_facts.json (SEC companyfacts). Todo en US$ salvo indicacion. Uso:
    import gbm_model as M ; M.DATA = Path('.../data') ; meta, rows, spl = M.chart('AAPL') ; ..."""
import json, datetime as dt
from pathlib import Path
LEDGER_CATEGORIES = ('reported', 'company_guidance', 'consensus', 'own_estimate', 'derived')   # derived = calculo determinista (extension de Singular, ver estandar_v2_3.md)
LEDGER_FIELDS = ('categoria', 'periodo', 'fuente', 'fecha')

def check_ledger(ledger):
    """Valida el ledger opcional del JSON: {campo: {categoria, periodo, fuente, fecha[, calculo]}}.
    -> lista de problemas (vacia = ok). `derived` exige `calculo`; el resto exige `fuente`. Un valor None es valido (se muestra «sin dato»)."""
    bad = []
    for k, v in (ledger or {}).items():
        if not isinstance(v, dict): bad.append(f'{k}: entrada no es dict'); continue
        c = v.get('categoria')
        if c not in LEDGER_CATEGORIES: bad.append(f'{k}: categoria invalida {c!r}'); continue
        for f in LEDGER_FIELDS:
            if not v.get(f) and not (f == 'fuente' and c == 'derived'): bad.append(f'{k}: falta {f}')
        if c == 'derived' and not v.get('calculo'): bad.append(f'{k}: derived sin calculo')
    return bad

DATA = Path('data')   # el reporte debe sobrescribirlo: M.DATA = HERE / 'data'

def chart(t):
    """-> (meta, [(fecha, cierre, volumen)], [(fecha_split, razon)])"""
    r = json.load(open(DATA / f'{t}_chart.json'))['chart']['result'][0]; q = r['indicators']['quote'][0]
    rows = [(dt.datetime.fromtimestamp(a, dt.UTC).date(), c, v) for a, c, v in zip(r['timestamp'], q['close'], q['volume']) if c is not None]
    spl = sorted((dt.datetime.fromtimestamp(v['date'], dt.UTC).date(), v['numerator'] / v['denominator']) for v in r.get('events', {}).get('splits', {}).values())
    return r['meta'], rows, spl

def completed(rows, cutoff):
    """Sesiones completas hasta la fecha de corte (ISO). Si el corte es hoy y el mercado sigue abierto, el ultimo punto es intradia: verificar regularMarketTime."""
    return [(d, c, v) for d, c, v in rows if str(d) <= cutoff]

def sma_series(x, n): return [None if i + 1 < n else sum(x[i + 1 - n:i + 1]) / n for i in range(len(x))]

def rsi_wilder(x, n=14):
    g = [max(x[i] - x[i - 1], 0) for i in range(1, len(x))]; l = [max(x[i - 1] - x[i], 0) for i in range(1, len(x))]
    ag, al = sum(g[:n]) / n, sum(l[:n]) / n; out = [None] * n; out.append(100 - 100 / (1 + ag / al) if al else 100)
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n; out.append(100 - 100 / (1 + ag / al) if al else 100)
    return out

def tech_block(dates, closes, quote, as_of, n_series=130):
    """Bloque tecnico: SMA50/200, RSI14 Wilder, rango 52 sem., series para graficas."""
    rsi, s50, s200 = rsi_wilder(closes), sma_series(closes, 50), sma_series(closes, 200); h52, l52 = max(closes[-252:]), min(closes[-252:])
    t = {'as_of': as_of, 'close_last': round(closes[-1], 2), 'sma50': round(s50[-1], 2), 'sma200': round(s200[-1], 2), 'rsi14': round(rsi[-1], 1),
         'sma200_slope_20d_pct': round((s200[-1] / s200[-21] - 1) * 100, 2), 'price_vs_sma200_pct': round((quote / s200[-1] - 1) * 100, 1), 'price_vs_sma50_pct': round((quote / s50[-1] - 1) * 100, 1),
         'hi52': round(h52, 2), 'lo52': round(l52, 2), 'hi52_date': str(dates[-252:][closes[-252:].index(h52)]), 'lo52_date': str(dates[-252:][closes[-252:].index(l52)]), 'drawdown_from_hi_pct': round((quote / h52 - 1) * 100, 1)}
    t['series'] = {'dates': [str(d) for d in dates[-n_series:]], 'price': [round(c, 2) for c in closes[-n_series:]], 'sma50': [round(v, 2) for v in s50[-n_series:]],
                   'sma200': [round(v, 2) for v in s200[-n_series:]], 'rsi14': [round(v, 1) for v in rsi[-n_series:]]}
    return t

def close_on_or_before(done, day):
    for d, c, _ in reversed(done):
        if str(d) <= day: return c

def returns(done, cutoff):
    def ret(days): return round((done[-1][1] / close_on_or_before(done, (dt.date.fromisoformat(cutoff) - dt.timedelta(days=days)).isoformat()) - 1) * 100, 1)
    return {'1M': ret(30), '3M': ret(91), '6M': ret(182), '1A': ret(365), '3A': ret(365 * 3), '5A': ret(365 * 5)}

def beta_corr(done, other_ticker, n=504):
    """Beta y correlacion de retornos diarios de los ultimos n dias vs otro ticker (SPY, QQQ, pares). -> (beta, corr, n_obs)"""
    ox = {d: c for d, c, _ in chart(other_ticker)[1]}; a, b = [], []
    for i in range(len(done) - n, len(done)):
        d, c = done[i][0], done[i][1]; p = done[i - 1]
        if d in ox and p[0] in ox: a.append(c / p[1] - 1); b.append(ox[d] / ox[p[0]] - 1)
    ma, mb = sum(a) / len(a), sum(b) / len(b); cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)); va = sum((x - ma) ** 2 for x in a); vb = sum((y - mb) ** 2 for y in b)
    return round(cov / vb, 2), round(cov / (va * vb) ** .5, 2), len(a)

def drawdown_episodes(dates, closes, threshold=-.15):
    """Caidas desde maximo previo >= umbral: [(fecha_pico, pico, fecha_valle, valle, %)]"""
    eps, pk, tr, inn = [], 0, 0, False
    for i, c in enumerate(closes):
        if c >= closes[pk]:
            if inn: eps.append((str(dates[pk]), round(closes[pk], 2), str(dates[tr]), round(closes[tr], 2), round((closes[tr] / closes[pk] - 1) * 100, 1))); inn = False
            pk = tr = i
        else:
            if c < closes[tr]: tr = i
            if c / closes[pk] - 1 <= threshold: inn = True
    if inn: eps.append((str(dates[pk]), round(closes[pk], 2), str(dates[tr]), round(closes[tr], 2), round((closes[tr] / closes[pk] - 1) * 100, 1)))
    return eps

def eps_annual(facts_file, splits, tag='EarningsPerShareDiluted'):
    """UPA anual de los 10-K (ajustada por splits posteriores a la fecha de presentacion). -> {fin_ejercicio: {eps, first_filed}}"""
    f = json.load(open(DATA / facts_file))['facts']['us-gaap'][tag]['units']['USD/shares']; by = {}
    for x in f:
        if x['form'] != '10-K' or 'start' not in x: continue
        if 350 <= (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days <= 380: by.setdefault(x['end'], []).append(x)
    out = {}
    for end, xs in by.items():
        last = max(xs, key=lambda z: z['filed']); val = last['val']
        for sd, ratio in splits:
            if sd.isoformat() > last['filed']: val /= ratio
        out[end] = {'eps': val, 'first_filed': min(z['filed'] for z in xs)}
    return out

def px_at(px, day, back=8):
    d0 = dt.date.fromisoformat(day)
    for k in range(back):
        if (d0 - dt.timedelta(days=k)) in px: return px[d0 - dt.timedelta(days=k)]

def pe_series(ticker, days, cap=150):
    """P/U en cada fecha de `days` = precio / UPA del ultimo 10-K ya presentado. None si UPA<=0 o P/U>cap. Usar las MISMAS fechas para empresa y pares."""
    _, rws, spl = chart(ticker); px = {d: c for d, c, _ in rws}; ea = eps_annual(f'{ticker}_facts.json', spl); res = []
    for X in days:
        cand = [(e, v) for e, v in ea.items() if v['first_filed'] <= X]
        if not cand: res.append(None); continue
        e, v = max(cand, key=lambda z: z[0]); pr = px_at(px, X); res.append(round(pr / v['eps'], 1) if pr and v['eps'] > 0 and pr / v['eps'] < cap else None)
    return res

def scen(name, rev, om, other, tax, shares, mult, prob, note, price):
    """Escenario a 12 meses: precio = UPA x multiplo. om = margen operativo (0.31). shares en millones. -> dict con ret_pct vs `price`."""
    oi = rev * om; ni = (oi + other) * (1 - tax); eps = ni / shares
    return dict(name=name, rev=rev, om_pct=om * 100, oi=round(oi), ni=round(ni), eps=round(eps, 2), shares=shares, tax_pct=tax * 100, other=other, multiple=mult,
                price=round(round(eps, 2) * mult, 0), prob=prob, assumption=note, ret_pct=round((round(round(eps, 2) * mult, 0) / price - 1) * 100, 1))

def expected(items, price):
    assert sum(s['prob'] for s in items) == 100, 'las probabilidades deben sumar 100'
    ep = sum(s['prob'] * s['price'] for s in items) / 100; return round(ep, 1), round((ep / price - 1) * 100, 1)

def entry_zone(price, po, exp_price, bear, bull, ttm_eps, fy1_eps, fcf, shares_m, now):
    """Fila del mapa de entrada: retornos a 12 meses por precio de compra."""
    return dict(price=price, base_ret=round((po / price - 1) * 100, 1), exp_ret=round((exp_price / price - 1) * 100, 1), bear_ret=round((bear / price - 1) * 100, 1), bull_ret=round((bull / price - 1) * 100, 1),
                pe_ttm=round(price / ttm_eps, 1), pe_fy1=round(price / fy1_eps, 1), fcf_yield=round(fcf / (price * shares_m) * 100, 2), vs_now=round((price / now - 1) * 100, 1))

def conviction_score(roic, fcf_growing, debt_ebitda, rev_growth, peg, upside_cons):
    """Rubrica Vboveda (100): ROIC>15 20, FCF positivo y creciente 20, Deuda/EBITDA<2x 20, ingresos>15% 20, PEG<1.5 10, upside a consenso>25% 10. None = sin dato = 0."""
    ok = lambda c: bool(c) if c is not None else False
    return [('ROIC > 15%', 20 if ok(roic and roic > 15) else 0, 20), ('FCF positivo y creciente', 20 if ok(fcf_growing) else 0, 20), ('Deuda/EBITDA < 2x', 20 if ok(debt_ebitda is not None and debt_ebitda < 2) else 0, 20),
            ('Ingresos > 15% anual', 20 if ok(rev_growth and rev_growth > 15) else 0, 20), ('PEG < 1.5', 10 if ok(peg and peg < 1.5) else 0, 10), ('Upside a consenso > 25%', 10 if ok(upside_cons and upside_cons > 25) else 0, 10)]

def insiders_summary(rows):
    """rows = data/insiders.json (codigo S/P, shares, price, tenb5_1). -> dict(ventas, acciones, usd, con_10b5_1, sin_plan=[...], compras)"""
    s = [x for x in rows if x.get('code') == 'S']; p = [x for x in rows if x.get('code') == 'P']; non = [x for x in s if not x['tenb5_1']]
    return dict(ventas=len(s), acciones=sum(x['shares'] for x in s), usd=sum(x['shares'] * x['price'] for x in s), con_10b5_1=len(s) - len(non), sin_plan=non, compras=len(p))
