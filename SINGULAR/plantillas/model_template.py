# -*- coding: utf-8 -*-
"""model_template — esqueleto del modelo de datos de UNA empresa para `TICKER gbm` (estandar v2.3).
Basado en model_aapl.py, pero las funciones de calculo viven en motor/gbm_model.py (no se duplican aqui).

QUE HACE: toma las cifras que TRANSCRIBES de 8-K/10-K (seccion `EMPRESA`), mas los precios (Yahoo Chart) y companyfacts (SEC)
de data/, ejecuta las aserciones aritmeticas y escribe data/<tk>_input.json (esquema en plantillas/schema_input.md).

USO
  python -I plantillas/model_template.py --demo            # dataset FICTICIO embebido, sin descargas; escribe data/ejemplo_input.json
  python -I plantillas/model_template.py --demo --out RUTA  # carpeta de salida distinta
  Reporte real: copia este archivo a <empresa>_<fecha>/model_<tk>.py, corre collect_template.py (llena data/),
  rellena cada `# TODO empresa:` de la seccion EMPRESA y ejecuta sin --demo.
Categorias del ledger: reported | company_guidance | consensus | own_estimate | derived (ver schema_input.md).
Unidades: US$ millones salvo que se indique (acciones en millones, UPA y precios en US$, porcentajes como 12.3 = 12.3%)."""
import sys, json, argparse, tempfile, random, statistics, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = next((a for a in [HERE, *HERE.parents] if (a / 'motor' / 'gbm_model.py').exists()), HERE)   # raiz del repo (contiene motor/)
WORK = ROOT if HERE.name == 'plantillas' else HERE      # copiado a reportes/<tk>_<fecha>/ trabaja en su propia carpeta
sys.path.insert(0, str(ROOT / 'motor'))          # python -I no agrega carpetas: se hace aqui
import gbm_model as M

# ======================================================================= PARAMETROS (arriba, editar por empresa)
TICKER = 'EJEMPLO'                     # TODO empresa: ticker en mayusculas (el JSON sera data/<ticker minusculas>_input.json)
CORTE = '2026-12-09'                   # TODO empresa: fecha de corte ISO; el ultimo cierre completo debe ser esta fecha
PEERS = ['PAR1', 'PAR2']               # TODO empresa: 2-4 pares (mismos que en collect_template.py); sus *_chart.json y *_facts.json deben existir en data/
BENCH = ['SPY', 'QQQ']                 # referencias de beta/correlacion
FY_LABELS = ['FY2023', 'FY2024', 'FY2025']   # TODO empresa: ejercicios historicos en orden cronologico (>=3; el ultimo = UDM si no hay trimestres mas nuevos)
FY_END = {'FY2023': '2023-12-31', 'FY2024': '2024-12-31', 'FY2025': '2025-12-31'}   # TODO empresa: cierre de cada ejercicio (ISO)
Q_YEARS = ['FY2024', 'FY2025']         # ejercicios con cuatro trimestres transcritos (para la aserción trimestres = año)
MARKET_OPEN_UTC_HOUR_CLOSE = 21        # 16:00 Nueva York ~ 21:00 UTC (invierno); sirve para avisar si el ultimo precio es intradia

# ======================================================================= EMPRESA: transcribir de fuentes primarias
def EMPRESA_DEMO():
    """Dataset FICTICIO (usado solo con --demo). Ninguna cifra es de una empresa real."""
    FY = {'FY2023': dict(rev=24000, gp=12000, oi=4800, ni=3700, eps=3.70, cfo=5000, capex=1000, da=800, sbc=400, bb=500, div=300, dil=1000.0),
          'FY2024': dict(rev=27000, gp=13800, oi=5400, ni=4250, eps=4.25, cfo=5600, capex=1100, da=850, sbc=420, bb=550, div=320, dil=1000.0),
          'FY2025': dict(rev=30000, gp=15600, oi=6000, ni=4750, eps=4.75, cfo=6300, capex=1200, da=900, sbc=450, bb=600, div=350, dil=1000.0)}
    Q = {'Q1FY24': dict(rev=6300, oi=1200, ni=950, eps=.95), 'Q2FY24': dict(rev=6600, oi=1320, ni=1050, eps=1.05), 'Q3FY24': dict(rev=6900, oi=1380, ni=1100, eps=1.10), 'Q4FY24': dict(rev=7200, oi=1500, ni=1150, eps=1.15),
         'Q1FY25': dict(rev=7000, oi=1350, ni=1050, eps=1.05), 'Q2FY25': dict(rev=7300, oi=1450, ni=1150, eps=1.15), 'Q3FY25': dict(rev=7700, oi=1550, ni=1250, eps=1.25), 'Q4FY25': dict(rev=8000, oi=1650, ni=1300, eps=1.30)}
    return dict(
        company='Empresa Ejemplo, S.A. (ficticia)', sector='Sector ficticio', cik='0000000000',
        FY=FY, Q=Q,
        CAT={'Segmento A': (18000, 16000), 'Segmento B': (9000, 8700), 'Segmento C': (3000, 2300)},    # (ejercicio actual, previo); suma = ventas
        GEO={'Region 1': (15000, 13500), 'Region 2': (15000, 13500)},                                      # (actual, previo); suma = ventas
        BS=dict(cash=3000, ms_cur=1500, ms_nc=500, debt_cur=500, debt_nc=2000, ta=20000, tl=8000, equity=12000, equity_prev=11000, shares_out=1000.0),
        shares_m=1000.0, shares_note='portada del 10-K, fecha ficticia',
        tax_rate_pct=21.0,
        CONS=dict(src='Consenso FICTICIO', n=20, pt_mean=115.0, pt_median=115.0, pt_low=90.0, pt_high=140.0, ratings=dict(strong_buy=5, buy=5, hold=8, sell=1, strong_sell=1),
                  fy1_label='FY2026', fy1_rev=33000, fy1_eps=5.10, fy2_label='FY2027', fy2_rev=36000, fy2_eps=5.60, latest=[['Banco Ficticio', 'Compra', 'Mantiene', '115', '2026-12-01']]),
        # (nombre, ingresos FY+1 propio, margen operativo, otros ingresos, tasa, acciones diluidas, multiplo, probabilidad, supuesto)
        SCEN=[('Bajista', 31500, .17, 0, .21, 1000, 16, 25, 'ficticio: crecimiento 5% y margen baja'),
              ('Base', 35000, .20, 0, .21, 1000, 20, 50, 'ficticio: crecimiento ~17%, margen estable'),
              ('Alcista', 38000, .22, 0, .21, 1000, 24, 25, 'ficticio: aceleracion y expansion de margen')],
        ZONE_PRICES={'A': 90.0, 'B': 80.0, 'C': 70.0}, MAXPCT=8.0, TRANCHES={'A': 2.5, 'B': 2.5, 'C': 3.0},
        ACCT=dict(total=10000.0, cash=500.0, deposit=0.0, deposit_date=None),
        PORT=dict(snapshot='ficticio', weights={'AAA': 40.0, 'BBB': 35.0, 'CCC': 25.0}, stocks=3, limit=7),
        NEW_DEBT=0, modo='comprar')

def EMPRESA():
    """TODO empresa: transcribir de fuentes primarias. Cada valor: 8-K EX-99.1 (resultados), 10-K (balance, segmentos, geografia, acciones en portada),
    consenso con fecha, escenarios propios. Deja None solo lo que de verdad no exista (se mostrara 'sin dato'). Las aserciones validan la aritmetica."""
    return dict(
        company=None,      # TODO empresa: razon social
        sector=None,       # TODO empresa: sector en una linea
        cik=None,          # TODO empresa: CIK de 10 digitos (para fuentes)
        FY={},             # TODO empresa: {'FY2025': dict(rev, gp, oi, ni, eps, cfo, capex, da, sbc, bb, div, dil)} desde 10-K (reported). dil = acciones diluidas promedio (m)
        Q={},              # TODO empresa: {'Q1FY25': dict(rev, oi, ni, eps), ...} 8-K EX-99.1; cuatro por ejercicio en Q_YEARS (reported)
        CAT={},            # TODO empresa: {'Segmento': (actual, previo)} nota de segmentos del 10-K; suma = ventas
        GEO={},            # TODO empresa: {'Region': (actual, previo)}; suma = ventas (o declara que es parcial en nota)
        BS=dict(cash=None, ms_cur=None, ms_nc=None, debt_cur=None, debt_nc=None, ta=None, tl=None, equity=None, equity_prev=None, shares_out=None),   # TODO empresa: balance del 10-K
        shares_m=None, shares_note=None,   # TODO empresa: acciones en circulacion (m) de la portada del 10-K, y fecha
        tax_rate_pct=None,                 # TODO empresa: tasa efectiva = impuesto / utilidad antes de impuestos
        CONS=dict(src=None, n=None, pt_mean=None, pt_median=None, pt_low=None, pt_high=None, ratings=dict(strong_buy=0, buy=0, hold=0, sell=0, strong_sell=0),
                  fy1_label=None, fy1_rev=None, fy1_eps=None, fy2_label=None, fy2_rev=None, fy2_eps=None, latest=[]),   # TODO empresa: consenso con fuente y fecha (consensus)
        SCEN=[],           # TODO empresa: tres tuplas (nombre, ingresos, margen_op, otros, tasa, acciones_dil, multiplo, prob, supuesto); probabilidades suman 100 (own_estimate)
        ZONE_PRICES={},    # TODO empresa: zonas A/B/C en US$ (descendentes) desde el analisis de valuacion
        MAXPCT=None, TRANCHES={},   # TODO empresa: posicion maxima en % de la cuenta y reparto por tramo (suma = maximo)
        ACCT=dict(total=None, cash=None, deposit=0.0, deposit_date=None),   # TODO empresa: valor de la cuenta, efectivo, depositos pendientes (dato del usuario)
        PORT=dict(snapshot=None, weights={}, stocks=None, limit=7),         # TODO empresa: pesos de cartera y fecha (si no hay captura: weights={} y se dice 'sin dato')
        NEW_DEBT=0, modo='comprar')   # modo: comprar | mantener | actualizar

# ======================================================================= DEMO: datos de mercado sinteticos (formato Yahoo Chart / SEC companyfacts)
def make_demo_data(d, E):
    """Escribe en la carpeta temporal `d` series sinteticas con el mismo formato que descarga collect_template.py. No toca la red."""
    rnd = random.Random(7); days = []; x = dt.date.fromisoformat('2016-12-01'); end = dt.date.fromisoformat(CORTE)
    while x <= end:
        if x.weekday() < 5: days.append(x)
        x += dt.timedelta(days=1)
    mk = [100.0]
    for _ in days[1:]: mk.append(mk[-1] * (1 + rnd.gauss(.0004, .01)))
    def series(beta, idio, drift, start, last):
        p = [start]
        for i in range(1, len(days)): p.append(p[-1] * (1 + drift + beta * (mk[i] / mk[i - 1] - 1) + rnd.gauss(0, idio)))
        k = last / p[-1]; return [v * k for v in p]
    def write_chart(t, closes):
        ts = [int(dt.datetime(a.year, a.month, a.day, 21, tzinfo=dt.timezone.utc).timestamp()) for a in days]
        r = dict(meta=dict(regularMarketPrice=closes[-1], regularMarketTime=ts[-1]), timestamp=ts, indicators=dict(quote=[dict(close=closes, volume=[int(2e6 * (1 + .3 * rnd.random())) for _ in days])]), events={})
        (d / f'{t}_chart.json').write_text(json.dumps(dict(chart=dict(result=[r]))), encoding='utf-8')
    write_chart(TICKER, series(1.1, .012, .0003, 30.0, 100.0))
    for p_ in PEERS: write_chart(p_, series(1.0, .011, .0003, 50.0, 80.0))
    write_chart('SPY', mk); write_chart('QQQ', [v * 1.2 for v in mk])
    def facts(eps_by_end):
        rows = [dict(form='10-K', start=f'{e[:4]}-01-01', end=e, filed=f'{int(e[:4]) + 1}-02-15', val=v) for e, v in eps_by_end.items()]
        return dict(facts={'us-gaap': {'EarningsPerShareDiluted': {'units': {'USD/shares': rows}}}})
    fy_eps = {FY_END[k]: v['eps'] for k, v in E['FY'].items()}
    for y in (2017, 2018, 2019, 2020, 2021, 2022): fy_eps[f'{y}-12-31'] = round(1.2 + .5 * (y - 2017), 2)
    (d / f'{TICKER}_facts.json').write_text(json.dumps(facts(fy_eps)), encoding='utf-8')
    for p_ in PEERS: (d / f'{p_}_facts.json').write_text(json.dumps(facts({f'{y}-12-31': round(2 + .4 * (y - 2017), 2) for y in range(2017, 2026)})), encoding='utf-8')

# ======================================================================= ASERCIONES (fallan con mensaje claro; no se ocultan discrepancias)
def check(cond, msg):
    if not cond: raise SystemExit('ASERCION FALLIDA: ' + msg)
def approx(a, b, tol=1.0): return abs(a - b) <= tol

def require_filled(E):
    miss = [k for k in ('company', 'sector', 'cik', 'shares_m', 'tax_rate_pct', 'MAXPCT') if E.get(k) is None] + [k for k in ('FY', 'Q', 'CAT', 'GEO', 'SCEN', 'ZONE_PRICES', 'TRANCHES') if not E.get(k)]
    miss += [f'BS.{k}' for k, v in E['BS'].items() if v is None] + [f'ACCT.{k}' for k in ('total', 'cash') if E['ACCT'].get(k) is None]
    if miss: raise SystemExit('Faltan datos en EMPRESA() (busca `# TODO empresa:`): ' + ', '.join(miss) + '\nUsa --demo para ver el flujo completo con datos ficticios.')

# ======================================================================= MODELO
def build(E, data_dir, quote_check=True):
    M.DATA = data_dir
    meta, rows, spl = M.chart(TICKER); QUOTE = round(meta['regularMarketPrice'], 2); qts = dt.datetime.fromtimestamp(meta['regularMarketTime'], dt.UTC)
    done = M.completed(rows, CORTE); dates = [r[0] for r in done]; closes = [r[1] for r in done]; vols = [r[2] for r in done]
    check(str(done[-1][0]) == CORTE, f'el ultimo cierre completo es {done[-1][0]} y el corte es {CORTE}: descarga de nuevo o ajusta CORTE')
    if abs(closes[-1] - QUOTE) >= .01 or qts.hour != MARKET_OPEN_UTC_HOUR_CLOSE:
        print(f'AVISO: precio actual {QUOTE} ({qts:%Y-%m-%d %H:%M} UTC) no coincide con el cierre {closes[-1]:.2f}; si es intradia no lo llames "cierre"')
    tech = M.tech_block(dates, closes, QUOTE, CORTE); tech['convention'] = 'cierres diarios completos (Yahoo Chart, ajustados por splits, sin dividendos); RSI14 suavizado de Wilder'
    returns = M.returns(done, CORTE)
    betas = {b: M.beta_corr(done, b) for b in BENCH}; corr_peers = {p: M.beta_corr(done, p)[1] for p in PEERS}
    episodes = M.drawdown_episodes(dates, closes, -.15)
    # --- P/U historico empresa y pares en las MISMAS fechas (45 dias despues de cada cierre de ejercicio, tope = corte)
    fy_ends = [FY_END[k] for k in FY_LABELS]
    cal_days = [min((dt.date.fromisoformat(e) + dt.timedelta(days=45)).isoformat(), CORTE) for e in fy_ends]
    pe_self = M.pe_series(TICKER, cal_days); pe_peers = {p: M.pe_series(p, cal_days) for p in PEERS}
    pe_vals = [v for v in pe_self if v]; pe_median = round(statistics.median(pe_vals), 1) if pe_vals else None

    # --- financieros (reported) y derivados
    FY = E['FY']
    for v in FY.values(): v['fcf'] = v['cfo'] - v['capex']; v['ebitda'] = v['oi'] + v['da']
    for y in Q_YEARS:                                                    # trimestres = ano
        yy = y[-2:]
        for k in ('rev', 'oi', 'ni'): check(sum(E['Q'][f'Q{i}FY{yy}'][k] for i in range(1, 5)) == FY[y][k], f'suma de trimestres {k} {y} != ejercicio')
        check(approx(sum(E['Q'][f'Q{i}FY{yy}']['eps'] for i in range(1, 5)), FY[y]['eps'], .06), f'suma de UPA trimestral {y} != UPA anual (tolerancia 0.06 por redondeo/acciones)')
    for y, v in FY.items(): check(approx(v['ni'] / v['dil'], v['eps'], .05), f'{y}: utilidad neta / acciones diluidas != UPA reportada')
    cur, prev = FY_LABELS[-1], FY_LABELS[-2]; T = FY[cur]
    sum_cur = sum(v[0] for v in E['CAT'].values()); sum_prev = sum(v[1] for v in E['CAT'].values())
    check(sum_cur == T['rev'], f'segmentos {cur} suman {sum_cur} y las ventas son {T["rev"]}'); check(sum_prev == FY[prev]['rev'], f'segmentos {prev} suman {sum_prev} y las ventas son {FY[prev]["rev"]}')
    check(sum(v[0] for v in E['GEO'].values()) == T['rev'], 'geografia actual no suma las ventas (si es parcial, declara la diferencia como fila "Otros")')
    B = dict(E['BS']); B['debt'] = B['debt_cur'] + B['debt_nc']; B['cash_total'] = B['cash'] + B['ms_cur'] + B['ms_nc']; B['net_cash'] = B['cash_total'] - B['debt']
    check(B['tl'] + B['equity'] == B['ta'], 'balance: pasivos + patrimonio != activos')
    SHARES = E['shares_m']; MCAP = QUOTE * SHARES; EV = MCAP - B['net_cash']
    check(approx(MCAP, QUOTE * SHARES, 1e-6), 'capitalizacion != precio x acciones')
    fcf_yield = T['fcf'] / MCAP * 100; tax = E['tax_rate_pct'] / 100

    # --- consenso
    C = E['CONS']; check(sum(C['ratings'].values()) == C['n'], 'distribucion de recomendaciones no suma n analistas')

    # --- escenarios a 12 meses: precio = UPA x multiplo
    SC = [M.scen(n, rev, om, other, tx, sh, mult, prob, note, QUOTE) for n, rev, om, other, tx, sh, mult, prob, note in E['SCEN']]
    check(sum(s['prob'] for s in SC) == 100, 'las probabilidades de los escenarios no suman 100')
    base = next(s for s in SC if s['name'] == 'Base'); PO, PO_EPS, PO_MULT = base['price'], base['eps'], base['multiple']
    check(abs(PO - PO_EPS * PO_MULT) < 1, f'PO {PO} != UPA {PO_EPS} x multiplo {PO_MULT}')
    exp_price, exp_ret = M.expected(SC, QUOTE)
    check(SC[0]['price'] < PO < SC[-1]['price'], 'orden de escenarios: bajista < base < alcista')

    # --- zonas de entrada, posicion maxima y tramos
    Z = {k: M.entry_zone(p, PO, exp_price, SC[0]['price'], SC[-1]['price'], T['eps'], C['fy1_eps'], T['fcf'], SHARES, QUOTE) for k, p in E['ZONE_PRICES'].items()}
    Z = {'ahora': M.entry_zone(QUOTE, PO, exp_price, SC[0]['price'], SC[-1]['price'], T['eps'], C['fy1_eps'], T['fcf'], SHARES, QUOTE), **Z}
    TR = E['TRANCHES']; check(abs(sum(TR.values()) - E['MAXPCT']) < 1e-9, 'los tramos no suman la posicion maxima')
    A = E['ACCT']; A['after_deposit'] = A['total'] + (A.get('deposit') or 0)
    tr_usd = {k: round(v / 100 * A['after_deposit'], 0) for k, v in TR.items()}; max_usd = round(E['MAXPCT'] / 100 * A['after_deposit'], 0)
    check(abs(max_usd - E['MAXPCT'] / 100 * A['after_deposit']) < 1, 'dolares de posicion maxima != % x cuenta')
    P_ = E['PORT']
    if P_['weights']: check(abs(sum(P_['weights'].values()) - 100) < 1.0, 'pesos de cartera no suman ~100')
    zp = list(E['ZONE_PRICES'].values()); check(all(a > b for a, b in zip(zp, zp[1:])), 'las zonas A > B > C deben ser descendentes')

    # --- Conviction Score (rubrica Vboveda, 100)
    nopat = T['oi'] * (1 - tax); ic_gross = B['equity'] + B['debt']; roic = nopat / ic_gross * 100
    eps_g = (T['eps'] / FY[prev]['eps'] - 1) * 100; pe_ttm = QUOTE / T['eps']; peg = pe_ttm / eps_g if eps_g > 0 else None
    debt_ebitda = B['debt'] / T['ebitda']; rev_g = (T['rev'] / FY[prev]['rev'] - 1) * 100; fcf_g = (T['fcf'] / FY[prev]['fcf'] - 1) * 100; up_cons = (C['pt_mean'] / QUOTE - 1) * 100
    pts = M.conviction_score(roic, T['fcf'] > 0 and fcf_g > 0, debt_ebitda, rev_g, peg, up_cons)
    ev_txt = [f'{roic:.0f}% (NOPAT / (patrimonio + deuda))', f'FCF {T["fcf"]:,.0f} vs {FY[prev]["fcf"]:,.0f} ({fcf_g:+.0f}%)', f'{debt_ebitda:.2f}x (deuda {B["debt"]:,.0f} / EBITDA {T["ebitda"]:,.0f})',
              f'{rev_g:+.1f}% anual', f'P/U UDM {pe_ttm:.1f}x / crecimiento UPA {eps_g:.1f}%' if peg else 'sin dato (UPA no crece)', f'objetivo promedio {C["pt_mean"]} vs {QUOTE}: {up_cons:+.1f}%']
    score = [(n, ev, p, mx) for (n, p, mx), ev in zip(pts, ev_txt)]; score_total = sum(x[2] for x in score); check(0 <= score_total <= 100, 'score fuera de 0-100')

    out = dict(
        meta=dict(ticker=TICKER, company=E['company'], sector=E['sector'], cik=E['cik'], report_date=CORTE, report_display=dt.date.fromisoformat(CORTE).strftime('%B %d, %Y'), cutoff=CORTE, modo=E['modo'],
                  quote_ts=qts.isoformat(), quote_note=f'US${QUOTE} cierre {CORTE} (Yahoo Chart)'),
        market=dict(price=QUOTE, shares_m=SHARES, shares_note=E['shares_note'], market_cap_m=round(MCAP), ev_m=round(EV), net_cash_m=B['net_cash'], beta_2y=betas['SPY'][0], beta_qqq=betas['QQQ'][0],
                    corr=dict(SPY=betas['SPY'][1], QQQ=betas['QQQ'][1], **corr_peers), n_obs=betas['SPY'][2], avg_vol_3m_m=round(sum(vols[-63:]) / 63 / 1e6, 1), returns_pct=returns, hi52=tech['hi52'], lo52=tech['lo52'],
                    dd_episodes=episodes, consensus=C, po=PO, po_eps=PO_EPS, po_mult=PO_MULT, po_potential_pct=round((PO / QUOTE - 1) * 100, 1)),
        technical=tech,
        financials=dict(FY=FY, Q=E['Q'], CAT={k: list(v) for k, v in E['CAT'].items()}, GEO={k: list(v) for k, v in E['GEO'].items()}, BS=B, TTM=T, new_debt=E['NEW_DEBT'], tax_rate=E['tax_rate_pct'],
                        fcf_yield_pct=round(fcf_yield, 2), pe=dict(ttm=round(pe_ttm, 1), fy1c=round(QUOTE / C['fy1_eps'], 1), fy2c=round(QUOTE / C['fy2_eps'], 1), base=round(QUOTE / PO_EPS, 1)), ev_ebitda=round(EV / T['ebitda'], 1),
                        roic_gross=round(roic, 1), debt_ebitda=round(debt_ebitda, 2), peg=round(peg, 2) if peg else None, eps_growth=round(eps_g, 1), nopat=round(nopat), rev_growth=round(rev_g, 1)),
        history=dict(fy_ends=fy_ends, cal_days=cal_days, pe_self=pe_self, pe_peers=pe_peers, pe_median=pe_median),
        scenarios=dict(items=SC, expected_price=exp_price, expected_return_pct=exp_ret),
        entry=dict(zones=Z, max_pct=E['MAXPCT'], tranches_pct=TR, tranches_usd=tr_usd, max_usd=max_usd),
        score=dict(items=score, total=score_total), portfolio=dict(**P_, acct=A))
    return out

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--demo', action='store_true', help='dataset ficticio, sin descargas')
    ap.add_argument('--out', help='carpeta de salida del JSON (por defecto data/ junto al script)'); ap.add_argument('--data', help='carpeta data/ con *_chart.json y *_facts.json (modo real)')
    a = ap.parse_args(argv); sys.stdout.reconfigure(encoding='utf-8')
    out_dir = Path(a.out) if a.out else WORK / 'data'; out_dir.mkdir(parents=True, exist_ok=True)
    if a.demo:
        E = EMPRESA_DEMO(); tmp = Path(tempfile.mkdtemp(prefix='gbm_demo_')); make_demo_data(tmp, E); data_dir = tmp; name = 'ejemplo'
    else:
        E = EMPRESA(); require_filled(E); data_dir = Path(a.data) if a.data else WORK / 'data'; name = TICKER.lower()
    out = build(E, data_dir)
    if a.demo: out['meta']['demo'] = 'DATOS FICTICIOS, no usar para decidir'
    f = out_dir / f'{name}_input.json'; f.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    s = out['scenarios']; print('OK', f); print('precio', out['market']['price'], 'cap', out['market']['market_cap_m'], 'PO', out['market']['po'], 'esperado', s['expected_price'], f"{s['expected_return_pct']:+.1f}%", 'score', out['score']['total'])
    print('zonas', {k: v['price'] for k, v in out['entry']['zones'].items()}, 'tramos US$', out['entry']['tranches_usd'], 'max US$', out['entry']['max_usd'])
if __name__ == '__main__': main()
