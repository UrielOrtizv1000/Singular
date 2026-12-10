# -*- coding: utf-8 -*-
"""Modelo auditable AAPL gbm (corte 2026-12-09). Lee data/*.json (SEC companyfacts + Yahoo Chart) y cifras transcritas del
10-K FY2026 (aapl-20260926.htm) y del 8-K EX-99.1 del 2026-11-02. Escribe data/aapl_input.json. US$ millones salvo indicacion.
Categorias: reported | consensus | own_estimate | derived."""
import json, statistics, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE / 'data'
CUTOFF = '2026-12-09'

def chart(t):
    r = json.load(open(D / f'{t}_chart.json'))['chart']['result'][0]
    ts = r['timestamp']; q = r['indicators']['quote'][0]
    rows = [(dt.datetime.fromtimestamp(a, dt.UTC).date(), c, v) for a, c, v in zip(ts, q['close'], q['volume']) if c is not None]
    spl = sorted((dt.datetime.fromtimestamp(v['date'], dt.UTC).date(), v['numerator'] / v['denominator']) for v in r.get('events', {}).get('splits', {}).values())
    return r['meta'], rows, spl

meta, rows, _ = chart('AAPL')
QUOTE = round(meta['regularMarketPrice'], 2); QUOTE_TS = dt.datetime.fromtimestamp(meta['regularMarketTime'], dt.UTC)
done = [(d, c, v) for d, c, v in rows if str(d) <= CUTOFF]
dates = [d for d, _, _ in done]; closes = [c for _, c, _ in done]; vols = [v for _, _, v in done]
assert str(done[-1][0]) == CUTOFF and abs(closes[-1] - QUOTE) < .01 and QUOTE_TS.hour == 21

def sma_series(x, n): return [None if i + 1 < n else sum(x[i + 1 - n:i + 1]) / n for i in range(len(x))]
def rsi_wilder(x, n=14):
    g = [max(x[i] - x[i - 1], 0) for i in range(1, len(x))]; l = [max(x[i - 1] - x[i], 0) for i in range(1, len(x))]
    ag, al = sum(g[:n]) / n, sum(l[:n]) / n; out = [None] * n
    out.append(100 - 100 / (1 + ag / al) if al else 100)
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n
        out.append(100 - 100 / (1 + ag / al) if al else 100)
    return out
rsi = rsi_wilder(closes); s50 = sma_series(closes, 50); s200 = sma_series(closes, 200)
h52 = max(closes[-252:]); l52 = min(closes[-252:])
tech = {'as_of': CUTOFF, 'convention': 'cierres diarios completos (Yahoo Chart, ajustados por splits, sin dividendos); RSI14 suavizado de Wilder',
        'close_last': round(closes[-1], 2), 'sma50': round(s50[-1], 2), 'sma200': round(s200[-1], 2), 'rsi14': round(rsi[-1], 1),
        'sma200_slope_20d_pct': round((s200[-1] / s200[-21] - 1) * 100, 2), 'price_vs_sma200_pct': round((QUOTE / s200[-1] - 1) * 100, 1),
        'price_vs_sma50_pct': round((QUOTE / s50[-1] - 1) * 100, 1), 'hi52': round(h52, 2), 'lo52': round(l52, 2),
        'hi52_date': str(dates[-252:][closes[-252:].index(h52)]), 'lo52_date': str(dates[-252:][closes[-252:].index(l52)]),
        'drawdown_from_hi_pct': round((QUOTE / h52 - 1) * 100, 1)}
N = 130
tech['series'] = {'dates': [str(d) for d in dates[-N:]], 'price': [round(c, 2) for c in closes[-N:]], 'sma50': [round(v, 2) for v in s50[-N:]],
                  'sma200': [round(v, 2) for v in s200[-N:]], 'rsi14': [round(v, 1) for v in rsi[-N:]]}

def close_on_or_before(day):
    for d, c, _ in reversed(done):
        if str(d) <= day: return c
def ret(days_back):
    d0 = (dt.date.fromisoformat(CUTOFF) - dt.timedelta(days=days_back)).isoformat()
    return round((closes[-1] / close_on_or_before(d0) - 1) * 100, 1)
returns = {'1M': ret(30), '3M': ret(91), '6M': ret(182), '1A': ret(365), '3A': ret(365 * 3), '5A': ret(365 * 5)}

def daily_rets(tk, n=504):
    _, r_, _ = chart(tk); px = {d: c for d, c, _ in r_}
    return px
def beta_corr(other):
    ox = daily_rets(other); a = []; b = []
    for i in range(len(done) - 504, len(done)):
        d, c = done[i][0], done[i][1]; p = done[i - 1]
        if d in ox and p[0] in ox: a.append(c / p[1] - 1); b.append(ox[d] / ox[p[0]] - 1)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)); va = sum((x - ma) ** 2 for x in a); vb = sum((y - mb) ** 2 for y in b)
    return round(cov / vb, 2), round(cov / (va * vb) ** .5, 2), len(a)
beta_spy, corr_spy, nobs = beta_corr('SPY'); beta_qqq, corr_qqq, _ = beta_corr('QQQ')
_, corr_msft, _ = beta_corr('MSFT'); _, corr_googl, _ = beta_corr('GOOGL'); _, corr_amzn, _ = beta_corr('AMZN')
avg_vol_3m = sum(vols[-63:]) / 63 / 1e6

runmax = closes[0]; dd_ep = []
for c in closes:
    runmax = max(runmax, c); dd_ep.append((c / runmax - 1) * 100)
mi = dd_ep.index(min(dd_ep)); ten_year_max_dd = round(min(dd_ep), 1); ten_year_max_dd_date = str(dates[mi])
# caidas desde maximo previo >= 20% (episodios, 10 anos)
episodes = []; peak_i = 0; in_ep = False; tr_i = 0
for i, c in enumerate(closes):
    if c >= closes[peak_i]:
        if in_ep: episodes.append((str(dates[peak_i]), round(closes[peak_i], 2), str(dates[tr_i]), round(closes[tr_i], 2), round((closes[tr_i] / closes[peak_i] - 1) * 100, 1))); in_ep = False
        peak_i = i; tr_i = i
    else:
        if c < closes[tr_i]: tr_i = i
        if (c / closes[peak_i] - 1) <= -.15: in_ep = True
if in_ep: episodes.append((str(dates[peak_i]), round(closes[peak_i], 2), str(dates[tr_i]), round(closes[tr_i], 2), round((closes[tr_i] / closes[peak_i] - 1) * 100, 1)))
price_events = {k: close_on_or_before(k) for k in ['2026-04-17', '2026-04-20', '2026-04-30', '2026-07-30', '2026-10-30', '2026-11-02', '2026-11-03', '2026-11-05', '2026-11-09', '2026-12-04', '2026-12-08']}
price_events['2026-12-09'] = closes[-1]
price_events['2026-10-30'] = close_on_or_before('2026-10-30'); price_events['2026-11-02'] = close_on_or_before('2026-11-02')
low_after_q = min(c for d, c, _ in done if str(d) >= '2026-11-02')

# ---------- EPS historico y P/U ----------
def eps_annual(cik_file, splits, tag='EarningsPerShareDiluted'):
    f = json.load(open(D / cik_file))['facts']['us-gaap'][tag]['units']['USD/shares']
    by = {}
    for x in f:
        if x['form'] != '10-K' or 'start' not in x: continue
        a = dt.date.fromisoformat(x['start']); b = dt.date.fromisoformat(x['end'])
        if not 350 <= (b - a).days <= 380: continue
        by.setdefault(x['end'], []).append(x)
    out = {}
    for end, xs in by.items():
        last = max(xs, key=lambda z: z['filed']); first = min(z['filed'] for z in xs); val = last['val']
        for sd, ratio in splits:
            if sd.isoformat() > last['filed']: val /= ratio
        out[end] = {'eps': val, 'first_filed': first}
    return out
_, arows, aspl = chart('AAPL'); apx = {d: c for d, c, _ in arows}; ea_a = eps_annual('AAPL_facts.json', aspl)
def px_at(px, day):
    d0 = dt.date.fromisoformat(day)
    for k in range(0, 8):
        if (d0 - dt.timedelta(days=k)) in px: return px[d0 - dt.timedelta(days=k)]
fy_ends = sorted(e for e in ea_a if e >= '2017-09-01')
pe_apple = [round(px_at(apx, e) / ea_a[e]['eps'], 1) for e in fy_ends]
def pe_series(tk, cik_file, days):
    _, rws, spl = chart(tk); px = {d: c for d, c, _ in rws}; ea = eps_annual(cik_file, spl); res = []
    for X in days:
        cand = [(e, v) for e, v in ea.items() if v['first_filed'] <= X]
        if not cand: res.append(None); continue
        e, v = max(cand, key=lambda z: z[0]); pr = px_at(px, X)
        res.append(round(pr / v['eps'], 1) if pr and v['eps'] > 0 and pr / v['eps'] < 150 else None)
    return res
cal_days = [(dt.date.fromisoformat(e) + dt.timedelta(days=45)).isoformat() for e in fy_ends]
cal_days = [min(x, CUTOFF) for x in cal_days]
pe_peers = {tk: pe_series(tk, f'{tk}_facts.json', cal_days) for tk in ['MSFT', 'GOOGL', 'AMZN']}
# Apple al mismo momento (P/U con ultimo 10-K presentado) para comparabilidad
pe_apple_same = pe_series('AAPL', 'AAPL_facts.json', cal_days)

# ---------- Financieros (US$ m) ----------
FY = {  # reported: 10-K / SEC companyfacts; FY2026 = 8-K EX-99.1 2026-11-02 y 10-K 2026-11-03
    'FY2022': dict(rev=394328, gp=170782, oi=119437, ni=99803, eps=6.11, cfo=122151, capex=10708, da=11104, sbc=9038, bb=89402, div=14841, dil=16325.8),
    'FY2023': dict(rev=383285, gp=169148, oi=114301, ni=96995, eps=6.13, cfo=110543, capex=10959, da=11519, sbc=10833, bb=77550, div=15025, dil=15812.5),
    'FY2024': dict(rev=391035, gp=180683, oi=123216, ni=93736, eps=6.08, cfo=118254, capex=9447, da=11445, sbc=11688, bb=94949, div=15234, dil=15408.1),
    'FY2025': dict(rev=416161, gp=195201, oi=133050, ni=112010, eps=7.46, cfo=111482, capex=12715, da=11698, sbc=12863, bb=90711, div=15421, dil=15004.7),
    'FY2026': dict(rev=478834, gp=233602, oi=158063, ni=132175, eps=8.98, cfo=145097, capex=9041, da=13423, sbc=13789, bb=86390, div=15721, dil=14720.3),
}
for v in FY.values(): v['fcf'] = v['cfo'] - v['capex']; v['ebitda'] = v['oi'] + v['da']
f_ = json.load(open(D / 'AAPL_facts.json'))['facts']['us-gaap']   # contraste contra SEC companyfacts
for y, (tg, key) in {'2026': ('Revenues', None)}.items(): pass
_rv = {x['end']: x['val'] for x in f_['RevenueFromContractWithCustomerExcludingAssessedTax']['units']['USD'] if x['form'] == '10-K' and 'start' in x and 350 <= (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days <= 380}
for y, e in {'FY2022': '2022-09-24', 'FY2023': '2023-09-30', 'FY2024': '2024-09-28', 'FY2025': '2025-09-27', 'FY2026': '2026-09-26'}.items():
    assert abs(_rv[e] / 1e6 - FY[y]['rev']) < 1, (y, _rv[e])
Q = {'Q1FY26': dict(rev=143756, oi=50852, ni=42097, eps=2.84), 'Q2FY26': dict(rev=111184, oi=35885, ni=29578, eps=2.01),
     'Q3FY26': dict(rev=109417, oi=35695, ni=29789, eps=2.02), 'Q4FY26': dict(rev=114477, oi=35631, ni=30711, eps=2.10)}
Q['Q1FY25'] = dict(rev=124300, oi=42832, ni=36330, eps=2.40)
Q['Q2FY25'] = dict(rev=95359, oi=29589, ni=24780, eps=1.65); Q['Q3FY25'] = dict(rev=94036, oi=28202, ni=23434, eps=1.57); Q['Q4FY25'] = dict(rev=102466, oi=32427, ni=27466, eps=1.85)
for y in ('25', '26'):
    assert sum(Q[f'Q{i}FY{y}']['rev'] for i in range(1, 5)) == FY[f'FY20{y}']['rev']
    assert sum(Q[f'Q{i}FY{y}']['oi'] for i in range(1, 5)) == FY[f'FY20{y}']['oi']
    assert sum(Q[f'Q{i}FY{y}']['ni'] for i in range(1, 5)) == FY[f'FY20{y}']['ni']
CAT = {'iPhone': (254098, 209586), 'Mac': (37929, 33708), 'iPad': (27929, 28023), 'Wearables, Hogar y Accesorios': (35577, 35686), 'Servicios': (123301, 109158)}
assert sum(v[0] for v in CAT.values()) == FY['FY2026']['rev'] and sum(v[1] for v in CAT.values()) == FY['FY2025']['rev']
GEO = {'Américas': (198083, 178353, 86008), 'Europa': (127604, 111032, 58098), 'China Mayor': (82378, 64377, 35326), 'Japón': (30908, 28703, 14650), 'Resto de Asia-Pacífico': (39861, 33696, 18386)}
assert sum(v[0] for v in GEO.values()) == FY['FY2026']['rev']
assert sum(v[2] for v in GEO.values()) - 54405 == FY['FY2026']['oi']
GM = dict(prod=(139659, 215874 + 139659), serv=(93943, 123301))  # margen bruto productos / servicios (10-K)
gm_prod = 39.3; gm_serv = 76.2
BS = dict(cash=36305, ms_cur=20417, ms_nc=80213, ar=43817, vendor_nt=39896, inv=14541, inv_prev=5718, ppe=52084, intang=20278, intang_prev=11093, ta=404548, ap=82252, cp=1997, td_cur=9906, td_nc=68208,
          tl=292455, equity=112093, equity_prev=73733, shares_out=14532.182, shares_prev=14773.260)
BS['cash_total'] = BS['cash'] + BS['ms_cur'] + BS['ms_nc']; BS['debt'] = BS['cp'] + BS['td_cur'] + BS['td_nc']; BS['net_cash'] = BS['cash_total'] - BS['debt']
assert BS['ta'] == 404548 and BS['tl'] + BS['equity'] == BS['ta']
SHARES = BS['shares_out']                      # 10-K portada, 2026-10-23 (m)
MCAP = QUOTE * SHARES; EV = MCAP - BS['net_cash']
T = FY['FY2026']                                # UDM = FY2026 (Q1 FY27 no se ha reportado)
fcf_yield = T['fcf'] / MCAP * 100
bb_div = T['bb'] + T['div']
NEW_NOTES = 7500                                # 8-K 2026-11-09: seis bonos + dos flotantes
assert 500 + 750 + 1000 + 1000 + 1000 + 1250 + 2000 == NEW_NOTES
TAX_RATE = 27062 / 159237

# ---------- Consenso (S&P Global via StockAnalysis, pagina 2026-12-09, ultima actualizacion 12-08) ----------
CONS = dict(src='S&P Global Market Intelligence (vía StockAnalysis.com, página descargada 2026-12-09)', n=44, pt_mean=349.41, pt_median=360.0, pt_low=250.0, pt_high=425.0,
            ratings=dict(strong_buy=20, buy=6, hold=12, sell=3, strong_sell=3), fy27_rev=528680, fy27_eps=9.42, fy27_oi=163340, fy27_ni=136290, fy27_gm=46.56,
            fy28_rev=571340, fy28_eps=10.57, fy27_fcf=None, rev_low27=479800, rev_high27=557900, eps_low27=8.16, eps_high27=10.06,
            latest=[['UBS', 'Neutral', 'Mantiene', '340', '2026-12-08'], ['Robert W. Baird', 'Compra', 'Reitera', '340', '2026-12-07'], ['Needham', 'Neutral', 'Mantiene', 'n/d', '2026-12-07'],
                    ['Morgan Stanley', 'Compra', 'Mantiene', '350 → 373', '2026-12-07'], ['Bank of America', 'Compra', 'Mantiene', '370', '2026-12-04']])
assert sum(CONS['ratings'].values()) == CONS['n']

# ---------- Escenarios a 12 meses (dic-2027): precio = UPA FY2028e x multiplo (el mercado de dic-2027 paga sobre los 12 meses siguientes = FY2028) ----------
def scen(name, rev, om, other, tax, shares, mult, prob, note):
    oi = rev * om; ni = (oi + other) * (1 - tax); eps = ni / shares
    return dict(name=name, rev=rev, om_pct=om * 100, oi=round(oi), ni=round(ni), eps=round(eps, 2), shares=shares, tax_pct=tax * 100, other=other, multiple=mult, price=round(round(eps, 2) * mult, 0), prob=prob, assumption=note)
SC = [scen('Bajista', 540000, .295, 500, .175, 14300, 24, 25, 'iPhone sin ciclo, memoria y aranceles comprimen margen; Servicios −fees por DMA/Epic/DOJ; P/U 24x'),
      scen('Base', 570000, .312, 1000, .17, 14250, 30, 50, 'Ventas ≈ consenso (+8%); margen op. 31.2% (sin reembolsos de aranceles); P/U 30x, sobre mediana de 10 años'),
      scen('Alcista', 590000, .325, 1500, .17, 14200, 35, 25, 'Siri AI e iPhone Duo aceleran; Servicios +14%; P/U 35x se mantiene en niveles actuales')]
assert sum(s['prob'] for s in SC) == 100
for s in SC: s['ret_pct'] = round((s['price'] / QUOTE - 1) * 100, 1)
exp_price = sum(s['prob'] * s['price'] for s in SC) / 100; exp_ret = (exp_price / QUOTE - 1) * 100
PO = SC[1]['price']; PO_EPS = SC[1]['eps']; PO_MULT = SC[1]['multiple']
assert abs(PO - PO_EPS * PO_MULT) < 1
pe_median_10y = statistics.median(pe_apple_same)
implied_mult_cons = CONS['pt_mean'] / CONS['fy28_eps']

# ---------- Mapa de precios de entrada y posicion maxima ----------
def at(price):
    return dict(price=price, base_ret=round((PO / price - 1) * 100, 1), exp_ret=round((exp_price / price - 1) * 100, 1), bear_ret=round((SC[0]['price'] / price - 1) * 100, 1),
                bull_ret=round((SC[2]['price'] / price - 1) * 100, 1), pe_ttm=round(price / T['eps'], 1), pe_fy27c=round(price / CONS['fy27_eps'], 1), pe_fy28b=round(price / PO_EPS, 1),
                fcf_yield=round(T['fcf'] / (price * SHARES) * 100, 2), vs_now=round((price / QUOTE - 1) * 100, 1))
ZONES = {'ahora': at(QUOTE), 'A': at(285), 'B': at(265), 'C': at(245)}
acct = dict(total=5537.0, cash=249.0, deposit=505.0, deposit_date='2026-12-30'); acct['after_deposit'] = acct['total'] + acct['deposit']
MAXPCT = 8.0; TR = {'A': 2.5, 'B': 2.5, 'C': 3.0}
assert abs(sum(TR.values()) - MAXPCT) < 1e-9
tr_usd = {k: round(v / 100 * acct['after_deposit'], 0) for k, v in TR.items()}; max_usd = round(MAXPCT / 100 * acct['after_deposit'], 0)
assert ZONES['A']['pe_ttm'] < pe_median_10y * 1.3

# ---------- Score ----------
nopat = T['oi'] * (1 - TAX_RATE)
ic = BS['equity'] + BS['debt'] - BS['cash_total']                     # capital invertido neto de efectivo (negativo/bajo => ROIC no significativo)
ic_gross = BS['equity'] + BS['debt']
roic_gross = nopat / ic_gross * 100; roe = T['ni'] / ((BS['equity'] + BS['equity_prev']) / 2) * 100
eps_prev = FY['FY2025']['eps']; eps_growth = (T['eps'] / eps_prev - 1) * 100; pe_ttm = QUOTE / T['eps']; peg = pe_ttm / eps_growth
debt_ebitda = BS['debt'] / T['ebitda']; rev_g = (T['rev'] / FY['FY2025']['rev'] - 1) * 100; fcf_g = (T['fcf'] / FY['FY2025']['fcf'] - 1) * 100
upside_cons = (CONS['pt_mean'] / QUOTE - 1) * 100
score = [('ROIC > 15%', f"{roic_gross:.0f}% sobre capital bruto (NOPAT {nopat/1000:.0f} mil M ÷ patrimonio + deuda); ROE {roe:.0f}% distorsionado por recompras", 20 if roic_gross > 15 else 0, 20),
         ('FCF positivo y creciente', f"FCF FY26 {T['fcf']/1000:.1f} mil M vs {FY['FY2025']['fcf']/1000:.1f} mil M FY25 ({fcf_g:+.0f}%); FY25 cayó vs FY24", 20 if fcf_g > 0 and T['fcf'] > 0 else 0, 20),
         ('Deuda/EBITDA < 2x', f"{debt_ebitda:.2f}x (deuda {BS['debt']/1000:.1f} mil M / EBITDA {T['ebitda']/1000:.0f} mil M); caja neta {BS['net_cash']/1000:.0f} mil M", 20 if debt_ebitda < 2 else 0, 20),
         ('Ingresos > 15% anual', f"FY26 {rev_g:+.1f}% (justo sobre el umbral); T4 +{(Q['Q4FY26']['rev']/Q['Q4FY25']['rev']-1)*100:.1f}%; consenso FY27 +10.4%", 20 if rev_g > 15 else 0, 20),
         ('PEG < 1.5', f"P/U UDM {pe_ttm:.1f}x ÷ crecimiento UPA {eps_growth:.1f}% = {peg:.2f}", 10 if peg < 1.5 else 0, 10),
         ('Upside a consenso > 25%', f"Objetivo promedio US${CONS['pt_mean']} vs US${QUOTE}: {upside_cons:+.1f}%", 10 if upside_cons > 25 else 0, 10)]
score_total = sum(x[2] for x in score)

port = dict(snapshot='2026-12-04 (pesos) / 2026-12-09 (cuenta informada)', weights={'MELI': 29.88, 'MSFT': 17.40, 'UBER': 16.21, 'NFLX': 15.40, 'GOOG': 13.11, 'ZETA': 8.00}, stocks=6, limit=7, acct=acct)

out = dict(
    meta=dict(ticker='AAPL', company='Apple Inc.', sector='Hardware de consumo y servicios', report_date=CUTOFF, report_display='Diciembre 09, 2026', cutoff=CUTOFF, quote_ts=QUOTE_TS.isoformat(),
              quote_note=f'US${QUOTE} cierre 2026-12-09 {QUOTE_TS:%H:%M} UTC (Yahoo Chart)'),
    market=dict(price=QUOTE, shares_m=SHARES, market_cap_m=round(MCAP), ev_m=round(EV), net_cash_m=BS['net_cash'], beta_2y=beta_spy, beta_qqq=beta_qqq, corr=dict(SPY=corr_spy, QQQ=corr_qqq, MSFT=corr_msft, GOOGL=corr_googl, AMZN=corr_amzn),
                avg_vol_3m_m=round(avg_vol_3m, 1), returns_pct=returns, hi52=tech['hi52'], lo52=tech['lo52'], price_events=price_events, ten_year_max_dd_pct=ten_year_max_dd, ten_year_max_dd_date=ten_year_max_dd_date,
                dd_episodes=episodes, low_since_q=round(low_after_q, 2), consensus=CONS, po=PO, po_eps=PO_EPS, po_mult=PO_MULT, po_potential_pct=round((PO / QUOTE - 1) * 100, 1), implied_mult_cons=round(implied_mult_cons, 1)),
    technical=tech,
    financials=dict(FY=FY, Q=Q, CAT=CAT, GEO=GEO, BS=BS, TTM=T, new_notes=NEW_NOTES, tax_rate=round(TAX_RATE * 100, 1), bb_div=bb_div, fcf_yield_pct=round(fcf_yield, 2),
                    pe=dict(ttm=round(pe_ttm, 1), fy27c=round(QUOTE / CONS['fy27_eps'], 1), fy28c=round(QUOTE / CONS['fy28_eps'], 1), fy28b=round(QUOTE / PO_EPS, 1)), ev_ebitda=round(EV / T['ebitda'], 1),
                    roic_gross=round(roic_gross, 1), roe=round(roe, 1), debt_ebitda=round(debt_ebitda, 2), peg=round(peg, 2), eps_growth=round(eps_growth, 1), nopat=round(nopat)),
    history=dict(fy_ends=fy_ends, pe_apple=pe_apple, pe_apple_same=pe_apple_same, pe_peers=pe_peers, pe_median_10y=round(pe_median_10y, 1), cal_days=cal_days),
    scenarios=dict(items=SC, expected_price=round(exp_price, 1), expected_return_pct=round(exp_ret, 1)),
    entry=dict(zones=ZONES, max_pct=MAXPCT, tranches_pct=TR, tranches_usd=tr_usd, max_usd=max_usd),
    score=dict(items=score, total=score_total), portfolio=port)
(D / 'aapl_input.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
import sys; sys.stdout.reconfigure(encoding='utf-8')
print('QUOTE', QUOTE, 'MCAP', round(MCAP), 'EV', round(EV), 'netcash', BS['net_cash'], 'FCF', T['fcf'], 'fcf yld', round(fcf_yield, 2), 'EV/EBITDA', round(EV / T['ebitda'], 1))
print('tech', {k: v for k, v in tech.items() if k != 'series'}); print('returns', returns, 'beta', beta_spy, 'qqq', beta_qqq, 'corr', corr_spy, corr_qqq, corr_msft, corr_googl, corr_amzn)
print('dd', ten_year_max_dd, ten_year_max_dd_date, episodes); print('events', price_events, low_after_q)
print('fy_ends', fy_ends); print('pe_apple', pe_apple, 'median', pe_median_10y); print('same', pe_apple_same); print('peers', pe_peers)
for s in SC: print(s)
print('exp', round(exp_price, 1), round(exp_ret, 1), 'PO', PO, 'implied cons mult', round(implied_mult_cons, 1))
for k, v in ZONES.items(): print(k, v)
print('score', score_total, [(x[0], x[2]) for x in score]); print('roic', roic_gross, 'roe', roe, 'peg', peg, 'tr', tr_usd, max_usd)
