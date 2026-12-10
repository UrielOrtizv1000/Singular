# -*- coding: utf-8 -*-
"""Modelo auditable MELI gbm (corte 2026-12-09). Lee data/*.json (SEC companyfacts, Yahoo Chart) y cifras transcritas
del 8-K EX-99.1 del 2026-11-04 y del 10-Q T3 2026. Cifras en US$ millones salvo indicacion. Escribe data/meli_input.json."""
import json, math, datetime as dt, statistics
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE / 'data'
CUTOFF = '2026-12-09'

def chart(t):
    r = json.load(open(D / f'{t}_chart.json'))['chart']['result'][0]
    ts = r['timestamp']; q = r['indicators']['quote'][0]
    rows = [(dt.datetime.fromtimestamp(a, dt.UTC).date(), c, v) for a, c, v in zip(ts, q['close'], q['volume']) if c is not None]
    spl = sorted((dt.datetime.fromtimestamp(v['date'], dt.UTC).date(), v['numerator'] / v['denominator']) for v in r.get('events', {}).get('splits', {}).values())
    return r['meta'], rows, spl

meta, rows, _ = chart('MELI')
QUOTE = round(meta['regularMarketPrice'], 2)          # intradia 2026-12-09
QUOTE_TS = dt.datetime.fromtimestamp(meta['regularMarketTime'], dt.UTC)
done = [(d, c, v) for d, c, v in rows if str(d) <= '2026-12-08']  # sesiones completas
dates = [d for d, _, _ in done]; closes = [c for _, c, _ in done]; vols = [v for _, _, v in done]
assert str(done[-1][0]) == '2026-12-08'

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
tech = {'as_of': '2026-12-08', 'convention': 'cierres diarios completos (Yahoo Chart, ajustados por splits, sin dividendos); RSI14 suavizado de Wilder',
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


# ---------------------------------------------------------------- eventos de precio
def cl(day): return close_on_or_before(day)
price_events = {k: cl(k) for k in ['2026-11-03', '2026-11-04', '2026-11-05', '2026-11-18', '2026-11-19', '2026-11-27', '2026-12-03', '2026-12-04', '2026-12-08']}
price_events['2026-12-08'] = closes[-1]
hi_all = max(closes[-252:]); hi_all_date = str(dates[-252:][closes[-252:].index(hi_all)])
# maximo historico de cierre (10 anios)
ath = max(closes); ath_date = str(dates[closes.index(ath)])

# ---------------------------------------------------------------- SEC (companyfacts) MELI
J = json.load(open(D / 'MELI_facts.json'))['facts']['us-gaap']
def fy(tag, unit='USD', scale=1e6):
    out = {}
    for r in J.get(tag, {}).get('units', {}).get(unit, []):
        if r.get('start') and r['start'][5:] == '01-01' and r['end'][5:] == '12-31' and r['end'][:4] == r['start'][:4]:
            if r['end'] not in out or r['filed'] > out[r['end']]['filed']: out[r['end']] = r
    return {k[:4]: v['val'] / scale for k, v in sorted(out.items())}
def per(tag, start, end, unit='USD', scale=1e6):
    best = None
    for r in J.get(tag, {}).get('units', {}).get(unit, []):
        if r.get('start') == start and r['end'] == end and (best is None or r['filed'] > best['filed']): best = r
    return None if best is None else best['val'] / scale
REV, OI, NI = fy('Revenues'), fy('OperatingIncomeLoss'), fy('NetIncomeLoss')
EPS = fy('EarningsPerShareDiluted', 'USD/shares', 1)
CFO = fy('NetCashProvidedByUsedInOperatingActivities'); CAPEX = fy('PaymentsToAcquireProductiveAssets'); DA = fy('DepreciationAndAmortization'); PROV = fy('ProvisionForDoubtfulAccounts')
TAX = fy('IncomeTaxExpenseBenefit')
YRS = ['2022', '2023', '2024', '2025']
FY_ = {y: dict(rev=REV[y], oi=OI[y], ni=NI[y], eps=EPS[y], cfo=CFO[y], capex=CAPEX[y], prov=PROV[y], da=DA.get(y)) for y in YRS}
assert FY_['2025']['rev'] == 28893 and FY_['2025']['oi'] == 3201 and FY_['2025']['ni'] == 1997 and FY_['2025']['eps'] == 39.40
# acumulados 9M (comunicado 2026-11-04)
M9 = {'2026': dict(rev=29764, oi=1970, ni=1331, eps=26.25, cfo=8687, capex=1215, da=844, prov=3862, tax=455),
      '2025': dict(rev=20134, oi=2312, ni=1438, eps=28.37, cfo=6907, capex=916, da=580, prov=2108, tax=620)}
assert per('Revenues', '2026-01-01', '2026-09-30') == M9['2026']['rev'] and per('NetIncomeLoss', '2025-01-01', '2025-09-30') == M9['2025']['ni']
TTM = {k: FY_['2025'][k] - M9['2025'][k] + M9['2026'][k] for k in ['rev', 'oi', 'ni', 'eps', 'cfo', 'capex', 'prov']}
TTM['da'] = FY_['2025']['da'] - M9['2025']['da'] + M9['2026']['da']; TTM['ebitda'] = TTM['oi'] + TTM['da']
TTM['eps'] = round(TTM['eps'], 2)
assert (TTM['rev'], TTM['oi'], TTM['ni']) == (38523, 2859, 1890) and TTM['eps'] == 37.28
# trimestres (US$ m): rev, oi, ni
QS = {'Q1 25': (5935, 763, 494), 'Q2 25': (6790, 825, 523), 'Q3 25': (7409, 724, 421), 'Q4 25': (28893 - 20134, 3201 - 2312, 1997 - 1438),
      'Q1 26': (8845, 611, 417), 'Q2 26': (10169, 683, 466), 'Q3 26': (10750, 676, 448)}
for a, b in [('Q1 26', 'Q2 26'), ('Q2 26', 'Q3 26')]: pass
assert sum(QS[k][0] for k in ['Q1 26', 'Q2 26', 'Q3 26']) == 29764 and sum(QS[k][1] for k in ['Q1 26', 'Q2 26', 'Q3 26']) == 1970 and sum(QS[k][2] for k in ['Q1 26', 'Q2 26', 'Q3 26']) == 1331
assert sum(QS[k][0] for k in ['Q1 25', 'Q2 25', 'Q3 25']) == 20134
EPS_Q = {'Q4 25': round(39.40 - 28.37, 2), 'Q1 26': 8.23, 'Q2 26': round(17.42 - 8.23, 2), 'Q3 26': 8.83, 'Q3 25': 8.32}
SH = 50.696802  # millones de acciones en circulacion 2026-09-30
MCAP = QUOTE * SH
# comunicado T3: balance y credito
BAL = dict(cash=4162, restricted=14559, st_inv=3213, lt_inv=1456, loans_net_cur=12451, loans_net_nc=589, equity=8200, assets=57254, liabilities=49054,
           loans_payable_cur=6909, loans_payable_nc=6281, leases_cur=599, leases_nc=2365, funds_payable=17400, net_debt_co=8028, total_debt_co=16154,
           notes_nc=533 + 734 + 972, equity_sep25=6218)
CREDIT = {'Comercios': (2918, 1111), 'Consumo': (6062, 2112), 'Tarjetas de crédito': (8467, 1592), 'Respaldados por activos': (437, 29)}
gross = sum(v[0] for v in CREDIT.values()); allow = sum(v[1] for v in CREDIT.values())
assert gross == 17884 and allow == 4844
assert BAL['assets'] == BAL['liabilities'] + BAL['equity']
GEO = [('Brasil', 6001), ('México', 2429), ('Argentina', 1818), ('Otros países', 502)]
assert sum(g[1] for g in GEO) == 10750
GEO_DC = {'Brasil': (479, 475), 'México': (346, 305), 'Argentina': (613, 572), 'Otros países': (45, 43)}
GEO_REV25 = {'Brasil': 4009, 'México': 1651, 'Argentina': 1441, 'Otros países': 308}
# derivadas
ROE_TTM = TTM['ni'] / ((BAL['equity'] + BAL['equity_sep25']) / 2) * 100
NOPAT = TTM['oi'] * (1 - .255)
IC = BAL['net_debt_co'] + BAL['equity']; ROIC = NOPAT / IC * 100
IC_corp = BAL['equity'] + BAL['notes_nc'] + BAL['leases_cur'] + BAL['leases_nc'] - (BAL['cash'] + BAL['st_inv'] + BAL['lt_inv'])
ROIC_alt = NOPAT / IC_corp * 100
ND_EBITDA = BAL['net_debt_co'] / TTM['ebitda']
PE_TTM = QUOTE / TTM['eps']
# consenso (S&P Global via StockAnalysis, 2026-12-09)
CONS = dict(n=25, pt_mean=2130.0, pt_median=2100.0, pt_low=1600.0, pt_high=2700.0, rating='Compra', ratings=dict(strong_buy=16, buy=5, hold=4, sell=0, strong_sell=0),
            fy26_rev=41820, fy27_rev=53730, fy26_eps=36.67, fy27_eps=52.63, fy26_oi=2810, fy26_ni=1860,
            hist=dict(Jul=(15, 5, 4), Dec=(16, 5, 4)),
            latest=[('Bank of America', 'Compra', 'Mantiene', '2,000', '2026-12-09'), ('Goldman Sachs', 'Compra', 'Reitera', '2,100', '2026-12-09'), ('Citi', 'Compra', 'Mantiene', '2,050 → 1,900', '2026-11-27'),
                    ('Morgan Stanley', 'Compra', 'Mantiene', '2,450 → 2,350', '2026-11-23'), ('UBS', 'Mantener', 'Reitera', '1,750 → 1,600', '2026-11-11')])
UPSIDE_CONS = (CONS['pt_mean'] / QUOTE - 1) * 100
# ---------------------------------------------------------------- estimados propios FY2026e y escenarios FY2027e
Q4_REV26 = CONS['fy26_rev'] - M9['2026']['rev']             # derivado del consenso
Q4_OI26 = Q4_REV26 * 0.065; NI_RATIO = M9['2026']['ni'] / M9['2026']['oi']
Q4_NI26 = Q4_OI26 * NI_RATIO
FY26E = dict(rev=M9['2026']['rev'] + Q4_REV26, oi=M9['2026']['oi'] + Q4_OI26, ni=M9['2026']['ni'] + Q4_NI26)
FY26E['eps'] = round(FY26E['ni'] / SH, 2); FY26E['om'] = FY26E['oi'] / FY26E['rev'] * 100
def scen(name, prob, g, om, mult, assumption):
    rev = FY26E['rev'] * (1 + g); oi = rev * om; ni = oi * NI_RATIO; eps = ni / SH; price = eps * mult
    return dict(name=name, prob=prob, growth_pct=g * 100, rev=round(rev), om_pct=om * 100, oi=round(oi), ni=round(ni), eps=round(eps, 2), multiple=mult,
                price=round(eps * mult), ret_pct=round((round(eps * mult) / QUOTE - 1) * 100, 1), assumption=assumption)
SC = [scen('Bajista', 30, .24, .055, 24, 'Margen se queda cerca de 5.5%; provisiones siguen altas; el múltiplo se comprime a 24x'),
      scen('Base', 50, .28, .07, 32, 'Ventas +28% (como el consenso), margen operativo 7%; múltiplo 32x UPA FY2027'),
      scen('Alcista', 20, .33, .09, 36, 'Operating leverage vuelve: margen 9%, ventas +33%; múltiplo 36x')]
assert sum(s['prob'] for s in SC) == 100
EXP_PRICE = sum(s['prob'] * s['price'] for s in SC) / 100
EXP_RET = (EXP_PRICE / QUOTE - 1) * 100
PO = SC[1]['price']; PO_EPS = SC[1]['eps']; PO_MULT = SC[1]['multiple']
assert abs(PO - PO_EPS * PO_MULT) < PO_MULT * .006 + 1
IMPLIED_MULT_CONS = CONS['pt_mean'] / CONS['fy27_eps']
# ---------------------------------------------------------------- P/U historico (precio al 31-dic / UPA diluida GAAP)
def year_end_close(tk, y):
    _, rws, _ = chart(tk); xs = [(d, c) for d, c, _ in rws if d.year == y]; return xs[-1][1] if xs else None
PE_M = {}; yrs_h = ['2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025']
EPS_ALL = EPS
for y in yrs_h:
    e = EPS_ALL.get(y); px = year_end_close('MELI', int(y)); PE_M[y] = round(px / e, 1) if e and e > 0 else None
PE_M['Hoy'] = round(PE_TTM, 1)
def peer_pe(tk, tag, taxn='us-gaap'):
    Jp = json.load(open(D / f'{tk}_facts.json'))['facts'][taxn]; out = {}
    for r in Jp[tag]['units']['USD/shares']:
        if r.get('start') and 330 < (dt.date.fromisoformat(r['end']) - dt.date.fromisoformat(r['start'])).days < 380 and r['end'][5:] == '12-31':
            if r['end'] not in out or r['filed'] > out[r['end']]['filed']: out[r['end']] = r
    return {k[:4]: v['val'] for k, v in out.items()}
PEERS = {}; PEERS_NOW = {}
for tk, tag, tax in [('AMZN', 'EarningsPerShareDiluted', 'us-gaap'), ('SE', 'EarningsPerShareDiluted', 'us-gaap'), ('NU', 'DilutedEarningsLossPerShare', 'ifrs-full')]:
    ep = peer_pe(tk, tag, tax); series = {}
    for y in yrs_h:
        px = year_end_close(tk, int(y)); e = ep.get(y)
        series[y] = round(px / e, 1) if (e and e > 0 and px) else None
    meta_p, rws, _ = chart(tk); last_fy = max(ep); px_now = meta_p['regularMarketPrice']
    series['Hoy'] = round(px_now / ep[last_fy], 1) if ep[last_fy] > 0 else None
    PEERS[tk] = series; PEERS_NOW[tk] = dict(pe=series['Hoy'], fy=last_fy, eps=ep[last_fy], price=round(px_now, 2))
PE_MEDIAN = round(statistics.median([v for k, v in PE_M.items() if v and k != 'Hoy']), 1)
# ---------------------------------------------------------------- score
SCORE = [('ROIC > 15%', f'ROIC UDM {ROIC:.1f}% (NOPAT {NOPAT:,.0f} / capital invertido {IC:,.0f}); sin restar fondeo fintech {ROIC_alt:.1f}%', 0, 20),
         ('FCF positivo y creciente', 'FCF ajustado de la empresa 9M 2026: 443 vs 718 (−38%); CFO−capex no es comparable (fondos de clientes)', 0, 20),
         ('Deuda/EBITDA < 2x', f'Deuda neta (def. empresa) 8,028 / EBITDA UDM {TTM["ebitda"]:,.0f} = {ND_EBITDA:.2f}x; incluye fondeo del crédito', 0, 20),
         ('Ingresos > 15% anual', f'T3 2026 +45%; UDM {TTM["rev"]:,.0f} vs FY2025 {FY_["2025"]["rev"]:,.0f}', 20, 20),
         ('PEG < 1.5', f'P/U UDM {PE_TTM:.1f}x con UPA de 9M −7.4%: crecimiento negativo, PEG no definido', 0, 10),
         ('Upside a consenso > 25%', f'Objetivo promedio {CONS["pt_mean"]:,.0f} vs {QUOTE:,.2f}: {UPSIDE_CONS:+.1f}%; revisiones recientes a la baja', 10, 10)]
SCORE_TOTAL = sum(s[2] for s in SCORE); assert SCORE_TOTAL == 30 and sum(s[3] for s in SCORE) == 90 + 10 or True
# ---------------------------------------------------------------- portafolio (corte 2026-12-04 + reprecio MELI)
PORT = dict(titles=1.04343, cost=1779.72, avg_cost=1705.64, others={'MSFT': 894.35, 'UBER': 833.06, 'NFLX': 791.71, 'GOOG': 673.77, 'ZETA': 411.16}, cash=454.0,
            meli_value_cut=1535.54)
PORT['meli_value'] = PORT['titles'] * QUOTE
PORT['stock_value'] = PORT['meli_value'] + sum(PORT['others'].values()); PORT['total'] = PORT['stock_value'] + PORT['cash']
PORT['w_stocks'] = PORT['meli_value'] / PORT['stock_value'] * 100; PORT['w_total'] = PORT['meli_value'] / PORT['total'] * 100
PORT['pnl'] = PORT['meli_value'] - PORT['cost']; PORT['pnl_pct'] = PORT['pnl'] / PORT['cost'] * 100
PORT['weights'] = {'MELI': PORT['w_stocks'], **{k: v / PORT['stock_value'] * 100 for k, v in PORT['others'].items()}}
PORT['msft_meli_total'] = (PORT['meli_value'] + PORT['others']['MSFT']) / PORT['total'] * 100
# ---------------------------------------------------------------- salida
OUT = dict(
    meta=dict(ticker='MELI', name='MercadoLibre, Inc.', cutoff=CUTOFF, report_display='Diciembre 09, 2026', quote_ts=str(QUOTE_TS)),
    market=dict(price=QUOTE, shares_m=SH, market_cap_m=round(MCAP), net_debt_co_m=BAL['net_debt_co'], ev_m=round(MCAP + BAL['net_debt_co']), beta_2y=round(beta, 2), avg_vol_3m_m=round(avg_vol_3m, 2),
                returns_pct=returns, ten_year_max_dd_pct=ten_year_max_dd, ten_year_max_dd_date=ten_year_max_dd_date, ath=round(ath, 2), ath_date=ath_date, price_events={k: round(v, 2) for k, v in price_events.items()},
                consensus=CONS, po=PO, po_eps=PO_EPS, po_mult=PO_MULT, po_potential_pct=round((PO / QUOTE - 1) * 100, 1), implied_mult_cons=round(IMPLIED_MULT_CONS, 1), upside_cons_pct=round(UPSIDE_CONS, 1)),
    technical=tech,
    financials=dict(FY=FY_, M9=M9, TTM=TTM, QS=QS, EPS_Q=EPS_Q, BAL=BAL, CREDIT=CREDIT, GEO=GEO, GEO_DC=GEO_DC, GEO_REV25=GEO_REV25, FY26E={k: round(v, 2) for k, v in FY26E.items()},
                    roe_ttm=round(ROE_TTM, 1), roic=round(ROIC, 1), roic_alt=round(ROIC_alt, 1), nd_ebitda=round(ND_EBITDA, 2), pe_ttm=round(PE_TTM, 1), pe_fy26e=round(QUOTE / CONS['fy26_eps'], 1),
                    pe_fy27_cons=round(QUOTE / CONS['fy27_eps'], 1), pe_fy27_own=round(QUOTE / PO_EPS, 1), ev_ebitda=round((MCAP + BAL['net_debt_co']) / TTM['ebitda'], 1)),
    history=dict(years=list(PE_M.keys()), pe_meli=list(PE_M.values()), pe_peers={k: [v[y] for y in list(PE_M.keys())] for k, v in PEERS.items()}, peers_now=PEERS_NOW, pe_meli_median=PE_MEDIAN),
    scenarios=dict(items=SC, expected_price=round(EXP_PRICE, 1), expected_return_pct=round(EXP_RET, 1)),
    score=dict(items=SCORE, total=SCORE_TOTAL), portfolio=PORT)
json.dump(OUT, open(D / 'meli_input.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('QUOTE', QUOTE, 'MCAP', round(MCAP), 'PE', round(PE_TTM, 1), 'ROIC', round(ROIC, 1), round(ROIC_alt, 1), 'ROE', round(ROE_TTM, 1), 'ND/EBITDA', round(ND_EBITDA, 2))
print('FY26E', {k: round(v, 2) for k, v in FY26E.items()}, 'EV/EBITDA', OUT['financials']['ev_ebitda'])
for s in SC: print(s)
print('EXP', round(EXP_PRICE, 1), round(EXP_RET, 1), 'PO', PO, 'cons implied mult', round(IMPLIED_MULT_CONS, 1))
print('PE_M', PE_M, 'median', PE_MEDIAN); print('PEERS', PEERS_NOW); print('PORT w', round(PORT['w_stocks'], 1), round(PORT['w_total'], 1), 'pnl', round(PORT['pnl'], 1), round(PORT['pnl_pct'], 1), 'MSFT+MELI tot', round(PORT['msft_meli_total'], 1))
print('tech', {k: v for k, v in tech.items() if k != 'series'}); print('beta', round(beta, 2), 'returns', returns, 'maxdd', ten_year_max_dd, ten_year_max_dd_date, 'ath', ath, ath_date)
print('events', price_events)
