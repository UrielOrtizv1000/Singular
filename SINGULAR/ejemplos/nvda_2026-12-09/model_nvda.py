# -*- coding: utf-8 -*-
"""Modelo auditable NVDA gbm (corte 2026-12-09). Lee data/*.json (SEC + Yahoo Chart) y los
datos transcritos de los comunicados 8-K (EX-99.1) del 2026-11-17 / 08-26 / 05-20 / 02-25 y escribe
data/nvda_input.json. Todas las cifras de resultados son US$ millones salvo que se indique.
Categorias del ledger: reported | company_guidance | consensus | own_estimate | derived."""
import json, math, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE / 'data'
CUTOFF = '2026-12-09'

def chart(t):
    r = json.load(open(D / f'{t}_chart.json'))['chart']['result'][0]
    ts = r['timestamp']; q = r['indicators']['quote'][0]
    rows = [(dt.datetime.fromtimestamp(a, dt.UTC).date(), c, v) for a, c, v in zip(ts, q['close'], q['volume']) if c is not None]
    spl = sorted((dt.datetime.fromtimestamp(v['date'], dt.UTC).date(), v['numerator'] / v['denominator']) for v in r.get('events', {}).get('splits', {}).values())
    return r['meta'], rows, spl

meta, rows, _ = chart('NVDA')
QUOTE = round(meta['regularMarketPrice'], 2)          # 132.12 intradia 2026-12-09 13:44 ET
QUOTE_TS = dt.datetime.fromtimestamp(meta['regularMarketTime'], dt.UTC)
done = [(d, c, v) for d, c, v in rows if str(d) <= '2026-12-09']  # sesiones completas (12-09 ya cerro)
dates = [d for d, _, _ in done]; closes = [c for _, c, _ in done]; vols = [v for _, _, v in done]
assert str(done[-1][0]) == '2026-12-09'

def sma(x, n): return sum(x[-n:]) / n
def sma_series(x, n): return [None if i + 1 < n else sum(x[i + 1 - n:i + 1]) / n for i in range(len(x))]
def rsi_wilder(x, n=14):
    g = [max(x[i] - x[i - 1], 0) for i in range(1, len(x))]; l = [max(x[i - 1] - x[i], 0) for i in range(1, len(x))]
    ag, al = sum(g[:n]) / n, sum(l[:n]) / n; out = [None] * n
    out.append(100 - 100 / (1 + ag / al) if al else 100)
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n
        out.append(100 - 100 / (1 + ag / al) if al else 100)
    return out  # alineado a x (len = len(x))
rsi = rsi_wilder(closes); s50 = sma_series(closes, 50); s200 = sma_series(closes, 200)
tech = {'as_of': '2026-12-09', 'convention': 'cierres diarios completos (Yahoo Chart, ajustados por splits, sin dividendos); RSI14 suavizado de Wilder',
        'close_last': round(closes[-1], 2), 'sma50': round(s50[-1], 2), 'sma200': round(s200[-1], 2), 'rsi14': round(rsi[-1], 1),
        'sma200_slope_20d_pct': round((s200[-1] / s200[-21] - 1) * 100, 2),
        'price_vs_sma200_pct': round((QUOTE / s200[-1] - 1) * 100, 1), 'price_vs_sma50_pct': round((QUOTE / s50[-1] - 1) * 100, 1),
        'hi52': round(max(closes[-252:]), 2), 'lo52': round(min(closes[-252:]), 2), 'hi52_date': str(dates[-252:][closes[-252:].index(max(closes[-252:]))]),
        'lo52_date': str(dates[-252:][closes[-252:].index(min(closes[-252:]))]), 'drawdown_from_hi_pct': round((QUOTE / max(closes[-252:]) - 1) * 100, 1)}
N = 130  # sesiones para graficas tecnicas
tech['series'] = {'dates': [str(d) for d in dates[-N:]], 'price': [round(c, 2) for c in closes[-N:]], 'sma50': [round(v, 2) for v in s50[-N:]],
                  'sma200': [round(v, 2) for v in s200[-N:]], 'rsi14': [round(v, 1) for v in rsi[-N:]]}

def close_on_or_before(day):
    for d, c, _ in reversed(done):
        if str(d) <= day: return c
def ret(days_back):
    d0 = (dt.date(2026, 12, 8) - dt.timedelta(days=days_back)).isoformat()
    return round((closes[-1] / close_on_or_before(d0) - 1) * 100, 1)
returns = {'1M': ret(30), '3M': ret(91), '6M': ret(182), '1A': ret(365), '3A': ret(365 * 3), '5A': ret(365 * 5)}
# beta 2 anos, retornos diarios vs SPY
_, spy_rows, _ = chart('SPY'); spy = {d: c for d, c, _ in spy_rows}
pairs = [(done[i][0], done[i][1], done[i - 1][1]) for i in range(len(done) - 504, len(done)) if done[i][0] in spy and done[i - 1][0] in spy]
rn = [c / p - 1 for _, c, p in pairs]; rs = []
for d, c, p in pairs:
    dd = [x for x in spy if x < d]; rs.append(spy[d] / spy[max(dd)] - 1)
mn, ms = sum(rn) / len(rn), sum(rs) / len(rs)
beta = sum((a - mn) * (b - ms) for a, b in zip(rn, rs)) / sum((b - ms) ** 2 for b in rs)
avg_vol_3m = sum(vols[-63:]) / 63 / 1e6

# drawdown record 10 anos (cierre a cierre, split-adjusted)
peak = closes[0]; maxdd = []
runmax = closes[0]; dd_ep = []
for i, c in enumerate(closes):
    runmax = max(runmax, c)
    dd_ep.append((c / runmax - 1) * 100)
dd_sorted = sorted(range(len(closes)), key=lambda i: dd_ep[i])[:1]
ten_year_max_dd = round(min(dd_ep), 1); ten_year_max_dd_date = str(dates[dd_sorted[0]])
closes_nov20 = close_on_or_before('2026-11-20'); close_nov23 = close_on_or_before('2026-11-23')
price_events = {'2026-11-07': close_on_or_before('2026-11-07'), '2026-11-11': close_on_or_before('2026-11-11'), '2026-11-17': close_on_or_before('2026-11-17'),
                '2026-11-20': closes_nov20, '2026-11-23': close_nov23, '2026-12-03': close_on_or_before('2026-12-03'), '2026-12-04': close_on_or_before('2026-12-04'),
                '2026-12-08': close_on_or_before('2026-12-08'), '2026-12-09': closes[-1]}

# ---------- EPS historico y P/U ----------
def eps_annual(cik_file, splits, tag='EarningsPerShareDiluted'):
    f = json.load(open(D / cik_file))['facts']['us-gaap'][tag]['units']['USD/shares']
    by = {}
    for x in f:
        if x['form'] != '10-K': continue
        a = dt.date.fromisoformat(x['start']); b = dt.date.fromisoformat(x['end'])
        if not 350 <= (b - a).days <= 380: continue
        by.setdefault(x['end'], []).append(x)
    out = {}
    for end, xs in by.items():
        last = max(xs, key=lambda z: z['filed']); first = min(z['filed'] for z in xs)
        val = last['val']
        for sd, ratio in splits:
            if sd.isoformat() > last['filed']: val /= ratio
        out[end] = {'eps': val, 'first_filed': first}
    return out

def pe_series(tk, cik_file, ends_dates):
    _, rws, spl = chart(tk); px = {d: c for d, c, _ in rws}
    ea = eps_annual(cik_file, spl); res = []
    for X in ends_dates:
        # ultimo ejercicio ya presentado (o terminado en X para NVDA)
        cand = [(e, v) for e, v in ea.items() if v['first_filed'] <= X]
        if not cand: res.append(None); continue
        e, v = max(cand, key=lambda z: z[0])
        d0 = dt.date.fromisoformat(X); pr = None
        for k in range(0, 6):
            pr = px.get(d0 - dt.timedelta(days=k))
            if pr: break
        pe = pr / v['eps'] if v['eps'] and v['eps'] > 0 else None
        res.append(round(pe, 1) if pe and pe < 400 else None)
    return res

fy_ends_nvda = ['2017-01-29', '2018-01-28', '2019-01-27', '2020-01-26', '2021-01-31', '2022-01-30', '2023-01-29', '2024-01-28', '2025-01-26', '2026-01-25']
# NVDA: P/U al cierre del propio ejercicio con la UPA de ese ejercicio (el 10-K sale ~1 mes despues)
_, nrows, nspl = chart('NVDA'); npx = {d: c for d, c, _ in nrows}; ea_n = eps_annual('NVDA_facts.json', nspl)
pe_nvda = []
for e in fy_ends_nvda:
    d0 = dt.date.fromisoformat(e)
    pr = next(npx[d0 - dt.timedelta(days=k)] for k in range(0, 6) if (d0 - dt.timedelta(days=k)) in npx)
    pe_nvda.append(round(pr / ea_n[e]['eps'], 1))
# comparables a la misma fecha (ultimo ejercicio presentado)
cal_dates = [(dt.date.fromisoformat(e) + dt.timedelta(days=45)).isoformat() for e in fy_ends_nvda]  # tras presentar 10-K
pe_peers = {'AVGO': pe_series('AVGO', 'AVGO_facts.json', cal_dates), 'MSFT': pe_series('MSFT', 'MSFT_facts.json', cal_dates), 'AMD': pe_series('AMD', 'AMD_facts.json', cal_dates)}
pe_nvda_now_gaap = None  # se llena despues

# ---------- TTM EPS de pares (GAAP diluido) ----------
def ttm_eps(cik_file, tk):
    _, rws, spl = chart(tk); f = json.load(open(D / cik_file))['facts']['us-gaap']['EarningsPerShareDiluted']['units']['USD/shares']
    fy = eps_annual(cik_file, spl); last_end = max(fy); eps_fy = fy[last_end]['eps']
    ytd = [x for x in f if x['form'] == '10-Q' and x['end'] > last_end and 'start' in x]
    # YTD mas largo disponible despues del ultimo FY
    best = None
    for x in ytd:
        dd = (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days
        if dd > 120 and (best is None or x['end'] > best['end'] or (x['end'] == best['end'] and x['filed'] > best['filed'])): best = x
    if best is None:  # solo trimestres de 3 meses
        for x in ytd:
            dd = (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days
            if 60 < dd < 110 and (best is None or x['end'] > best['end']): best = x
    pr_end = (dt.date.fromisoformat(best['end']) - dt.timedelta(days=365)).isoformat(); pr_start = (dt.date.fromisoformat(best['start']) - dt.timedelta(days=365)).isoformat()
    prior = [x for x in f if x['form'] == '10-Q' and abs((dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(pr_end)).days) <= 7 and abs((dt.date.fromisoformat(x['start']) - dt.date.fromisoformat(pr_start)).days) <= 7]
    pv = max(prior, key=lambda z: z['filed'])['val']
    adj = 1.0
    for sd, ratio in spl:
        if sd.isoformat() > best['filed']: adj *= ratio
    t = eps_fy + best['val'] / adj - pv / adj
    px = [c for d, c, _ in rws][-1]
    return {'ttm_eps': round(t, 2), 'fy_end': last_end, 'ytd_end': best['end'], 'price': round(px, 2), 'pe': round(px / t, 1) if t > 0 else None}
peers_now = {tk: ttm_eps(f'{tk}_facts.json', tk) for tk in ['AVGO', 'MSFT', 'AMD']}

# ---------- Financieros NVDA (US$ m) ----------
FY = {  # reported, 10-K FY (companyfacts SEC); capex = PaymentsToAcquireProductiveAssets
    'FY2023': dict(rev=26974, oi=4224, ni=4368, cfo=5641, capex=1833, da=1544, cash=3389, ms=9907, debt=10953, eps=0.17, dil=25070),
    'FY2024': dict(rev=60922, oi=32972, ni=29760, cfo=28090, capex=1069, da=1508, cash=7280, ms=18704, debt=9709, eps=1.19, dil=24940),
    'FY2025': dict(rev=130497, oi=81453, ni=72880, cfo=64089, capex=3236, da=1864, cash=8589, ms=34621, debt=8463, eps=2.94, dil=24804),
    'FY2026': dict(rev=215938, oi=130387, ni=120067, cfo=102718, capex=6042, da=2843, cash=10605, ms=39065, debt=8468, eps=4.90, dil=24514),
}
F9_27 = dict(rev=293681, oi=194791, ni=183297, cfo=122675, capex=8856 + 147, da=3378, eps=7.55, dil=24287)   # 9M FY27 reported (8-K 2026-11-17)
F9_26 = dict(rev=147811, oi=86088, ni=77107, cfo=66530, capex=4758 + 97, da=2031, eps=3.14, dil=24542)      # 9M FY26 comparativo
Q = {'Q3FY27': dict(rev=115844, oi=77520, ni=65287, eps=2.70, gm=74.8), 'Q2FY27': dict(rev=96221, oi=63734, ni=59688, eps=2.46, gm=75.0),
     'Q3FY26': dict(rev=57006, oi=36010, ni=31910, eps=1.30, gm=73.4)}
Q1 = dict(rev=F9_27['rev'] - Q['Q3FY27']['rev'] - Q['Q2FY27']['rev'], oi=F9_27['oi'] - Q['Q3FY27']['oi'] - Q['Q2FY27']['oi'])
Q4FY26 = dict(rev=FY['FY2026']['rev'] - F9_26['rev'], oi=FY['FY2026']['oi'] - F9_26['oi'], ni=FY['FY2026']['ni'] - F9_26['ni'], eps=round(FY['FY2026']['eps'] - F9_26['eps'], 2))
assert abs(Q1['rev'] - 81616) <= 1  # coincide con 8-K Q1 ($81.6 mil millones)
TTM = {k: FY['FY2026'][k] - F9_26[k] + F9_27[k] for k in ['rev', 'oi', 'ni', 'cfo', 'capex', 'da']}
TTM['eps'] = round(FY['FY2026']['eps'] - F9_26['eps'] + F9_27['eps'], 2)
TTM['fcf'] = TTM['cfo'] - TTM['capex']; TTM['ebitda'] = TTM['oi'] + TTM['da']
FCF_CO = {'FY2026': 96676, '9M27': 113672, '9M26': 61675}   # FCF segun comunicado (CFO - compras PP&E/intang. - pagos de principal)
fcf_ttm_company = FCF_CO['FY2026'] - FCF_CO['9M26'] + FCF_CO['9M27']
for k, v in FY.items(): v['fcf'] = v['cfo'] - v['capex']
assert abs((FY['FY2026']['cfo'] - FY['FY2026']['capex']) - FCF_CO['FY2026']) < 120  # difiere por pagos de principal (~US$0.1 mil millones)

BS_Q3 = dict(cash=29089, debt_sec=24423, eq_sec=44219, nonmkt=65528, ltd=32371, st_debt=0, equity=266666, lease_lt=5777, inventories=39724, ar=81033)
cash_plus_debtsec = BS_Q3['cash'] + BS_Q3['debt_sec']
net_cash_q3 = cash_plus_debtsec - BS_Q3['ltd'] - BS_Q3['st_debt']
SHARES_BASIC_Q3 = 24106  # m, promedio ponderado basico T3 FY27 (portada del 10-Q T3 no presentada)
SHARES = SHARES_BASIC_Q3
MCAP = QUOTE * SHARES
ev = MCAP - net_cash_q3

# ---------- Estimaciones: guia (company_guidance) y propias ----------
Q4G = dict(rev=130000, gm=0.715, opex_gaap=11000, opex_ng=10700, tax=0.17)     # guia 2026-11-17 (+-3%; GM 71.0-72.0%); trimestre de 14 semanas
Q4_oi = Q4G['rev'] * Q4G['gm'] - Q4G['opex_gaap']
Q4_ni = (Q4_oi + 300) * (1 - Q4G['tax'])
Q4_eps = Q4_ni / 24100
FY27e = dict(rev=F9_27['rev'] + Q4G['rev'], oi=F9_27['oi'] + Q4_oi)
FY27e['ni'] = F9_27['ni'] + Q4_ni
FY27e['eps_gaap'] = round(F9_27['eps'] + Q4_eps, 2)
ng_eps_9m = 6.77  # no-GAAP (incluye SBC) 9M FY27, comunicado
Q4_ng_ni = (Q4G['rev'] * Q4G['gm'] - Q4G['opex_ng'] + 300) * (1 - Q4G['tax'])
FY27e['eps_ng'] = round(ng_eps_9m + Q4_ng_ni / 24100, 2)
CONS = dict(src='S&P Global Market Intelligence (via StockAnalysis.com, pagina descargada 2026-12-09, 13:45 ET)', n=65, pt_mean=235.63, pt_median=230.0, pt_low=130.0, pt_high=369.0,
            ratings=dict(strong_buy=40, buy=11, hold=12, sell=0, strong_sell=2), fy27_rev=423130, fy27_eps_ng=9.65, fy28_rev=725700, fy28_eps_ng=16.61)
assert sum(CONS['ratings'].values()) == CONS['n']

def scen(name, rev, gm, opex, other, tax, shares, mult, prob, note):
    oi = rev * gm - opex; ni = (oi + other) * (1 - tax); eps = ni / shares
    return dict(name=name, rev=rev, gm_pct=gm * 100, opex=opex, oi=round(oi), oi_margin_pct=round(oi / rev * 100, 1), ni=round(ni), eps=round(eps, 2),
                multiple=mult, price=round(eps * mult, 0), prob=prob, assumption=note)
SC = [scen('Bajista', 420000, .68, 46000, 3000, .17, 24100, 9, 30, 'Pausa de capex IA; GM 68%; sanciones/penas y deterioro de gobierno; P/U 9x'),
      scen('Base', 560000, .72, 47000, 4000, .17, 23900, 14, 50, 'Rubin y backlog sostienen +30% FY28; GM 72%; P/U 14x con prima de riesgo de gobierno'),
      scen('Alcista', 700000, .73, 49000, 5000, .17, 23800, 18, 20, 'Demanda cercana al consenso de ventas; GM 73%; P/U 18x al disiparse la incertidumbre')]
assert sum(s['prob'] for s in SC) == 100
for s in SC: s['ret_pct'] = round((s['price'] / QUOTE - 1) * 100, 1)
exp_price = sum(s['prob'] * s['price'] for s in SC) / 100; exp_ret = (exp_price / QUOTE - 1) * 100
PO = SC[1]['price']; PO_EPS = SC[1]['eps']; PO_MULT = SC[1]['multiple']
assert abs(PO - PO_EPS * PO_MULT) < 1

# ---------- Score (100 pts) ----------
nopat = TTM['oi'] * (1 - 0.17)
ic_a = BS_Q3['equity'] + BS_Q3['ltd'] + BS_Q3['lease_lt'] - cash_plus_debtsec         # restando efectivo+bonos
ic_b = BS_Q3['equity'] + BS_Q3['ltd'] + BS_Q3['lease_lt']                              # sin restar efectivo
ic_c = ic_b - BS_Q3['nonmkt'] - BS_Q3['eq_sec']                                         # sin inversiones en acciones/no negociables
roic = dict(a=round(nopat / ic_a * 100, 1), b=round(nopat / ic_b * 100, 1), c=round(nopat / ic_c * 100, 1), nopat=round(nopat), ic_a=ic_a, ic_b=ic_b, ic_c=ic_c)
_f = json.load(open(D / 'NVDA_facts.json'))['facts']['us-gaap']['EarningsPerShareDiluted']['units']['USD/shares']
_9m25 = max([x for x in _f if x.get('start') == '2024-01-29' and x['end'] == '2024-10-27' and x['form'] == '10-Q'], key=lambda z: z['filed'])['val']
ttm_eps_prior = FY['FY2025']['eps'] + 0 - _9m25 + F9_26['eps']  # UDM al T3 FY26 = FY25 - 9M FY25 + 9M FY26 (SEC companyfacts)
assert ttm_eps_prior > 0
pe_ttm = QUOTE / TTM['eps']
eps_growth_ttm = (TTM['eps'] / ttm_eps_prior - 1) * 100
peg = pe_ttm / eps_growth_ttm
debt_ebitda = BS_Q3['ltd'] / TTM['ebitda']
score = [('ROIC > 15%', f"{roic['a']}% (NOPAT {nopat/1000:.0f} mil M / capital invertido); {roic['b']}%/{roic['c']}% con tratamientos alternos", 20, 20),
         ('FCF positivo y creciente', f"FCF UDM {fcf_ttm_company/1000:.1f} mil M vs FY26 {FCF_CO['FY2026']/1000:.1f} mil M (misma definicion de la empresa)", 20, 20),
         ('Deuda/EBITDA < 2x', f"{debt_ebitda:.2f}x (deuda LP {BS_Q3['ltd']/1000:.1f} mil M / EBITDA UDM {TTM['ebitda']/1000:.0f} mil M)", 20, 20),
         ('Ingresos > 15% anual', f"T3 FY27 +103% a/a; UDM {TTM['rev']/1000:.0f} mil M vs FY26 {FY['FY2026']['rev']/1000:.0f} mil M", 20, 20),
         ('PEG < 1.5', f"P/U UDM GAAP {pe_ttm:.1f}x / crecimiento UPA UDM {eps_growth_ttm:.0f}% = {peg:.2f} (inflado por ciclo; no es PEG normalizado)", 10, 10),
         ('Upside a consenso > 25%', f"Objetivo promedio US${CONS['pt_mean']} vs US${QUOTE}: {(CONS['pt_mean']/QUOTE-1)*100:.0f}%. Objetivos anteriores al 10-Q del 12-09", 10, 10)]
score_total = sum(x[2] for x in score)
assert score_total == 100

# ---------- Portafolio ----------
acct_total = 5593.59  # 2026-12-04: 5,139.59 en 6 acciones + 454 cash (corte del usuario; no es cotizacion en vivo)
port = dict(snapshot='2026-12-04', stock_value=5139.59, cash=454.00, total=acct_total, stocks=6, limit=7,
            weights={'MELI': 29.88, 'MSFT': 17.40, 'UBER': 16.21, 'NFLX': 15.40, 'GOOG': 13.11, 'ZETA': 8.00})

# ---------- Salida ----------
out = dict(
    meta=dict(ticker='NVDA', company='NVIDIA Corporation', sector='Semiconductores / infraestructura de IA', report_date=CUTOFF, report_display='Diciembre 09, 2026', cutoff=CUTOFF,
              quote_ts=QUOTE_TS.isoformat(), quote_note=f'US${QUOTE} cierre {QUOTE_TS:%Y-%m-%d %H:%M} UTC (Yahoo Chart). El 10-Q se acepto a las 21:41 UTC, DESPUES del cierre: el precio aun no refleja el 10-Q.'),
    market=dict(price=QUOTE, shares_m=SHARES, market_cap_m=round(MCAP), ev_m=round(ev), net_cash_m=round(net_cash_q3), beta_2y=round(beta, 2), avg_vol_3m_m=round(avg_vol_3m, 1),
                returns_pct=returns, hi52=tech['hi52'], lo52=tech['lo52'], price_events=price_events, ten_year_max_dd_pct=ten_year_max_dd, ten_year_max_dd_date=ten_year_max_dd_date,
                consensus=CONS, po=PO, po_eps=PO_EPS, po_mult=PO_MULT, po_potential_pct=round((PO / QUOTE - 1) * 100, 1)),
    technical=tech,
    financials=dict(FY=FY, F9_27=F9_27, F9_26=F9_26, TTM=TTM, Q=Q, Q1FY27=Q1, Q4FY26=Q4FY26, FCF_company=FCF_CO, fcf_ttm_company=fcf_ttm_company, balance_q3=BS_Q3, guide_q4=Q4G,
                    FY27e=FY27e, Q4_oi=round(Q4_oi), Q4_eps_gaap=round(Q4_eps, 2), pe=dict(ttm_gaap=round(pe_ttm, 1), fy27e_ng=round(QUOTE / FY27e['eps_ng'], 1), fy28e_own=round(QUOTE / SC[1]['eps'], 1),
                    fy27e_cons=round(QUOTE / CONS['fy27_eps_ng'], 1), fy28e_cons=round(QUOTE / CONS['fy28_eps_ng'], 1)), ev_ebitda_ttm=round(ev / TTM['ebitda'], 1), fcf_yield_ttm_pct=round(fcf_ttm_company / MCAP * 100, 1),
                    roic=roic, debt_ebitda=round(debt_ebitda, 2), peg=round(peg, 2), eps_ttm_prior=round(ttm_eps_prior, 2), eps_growth_ttm_pct=round(eps_growth_ttm, 1)),
    history=dict(fy_ends=fy_ends_nvda, pe_nvda=pe_nvda, pe_peers=pe_peers, peers_now=peers_now, pe_nvda_median_10y=round(__import__('statistics').median(pe_nvda), 1)),
    scenarios=dict(items=SC, expected_price=round(exp_price, 1), expected_return_pct=round(exp_ret, 1)),
    score=dict(items=score, total=score_total), portfolio=port,
)
(D / 'nvda_input.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('QUOTE', QUOTE, 'MCAP', round(MCAP), 'TTM', TTM, 'FY27e', FY27e, 'FY27e eps_ng', FY27e['eps_ng'])
print('P/E ttm', round(pe_ttm, 1), 'PEG', round(peg, 2), 'ROIC', roic, 'debt/ebitda', round(debt_ebitda, 2), 'EV/EBITDA', round(ev / TTM['ebitda'], 1), 'FCF yield', round(fcf_ttm_company / MCAP * 100, 1))
print('tech', {k: v for k, v in tech.items() if k != 'series'}); print('returns', returns, 'beta', round(beta, 2), 'avgvol', round(avg_vol_3m, 1), '10y dd', ten_year_max_dd, ten_year_max_dd_date)
print('pe_nvda', pe_nvda); print('peers', pe_peers); print('peers_now', peers_now)
for s in SC: print(s)
print('exp', round(exp_price, 1), round(exp_ret, 1), 'PO', PO, round((PO / QUOTE - 1) * 100, 1))
