# -*- coding: utf-8 -*-
"""Descarga de datos primarios para `TICKER gbm` (plantilla v2.3). Uso:
   python collect_template.py TICKER CIK10 [PAR1:CIK PAR2:CIK ...] --out RUTA/data
   ej.: python collect_template.py AAPL 0000320193 MSFT:0000789019 GOOGL:0001652044 --out ../aapl_2026-12-09/data
Descarga: Yahoo Chart 10y (TICKER, pares, SPY, QQQ), SEC companyfacts (TICKER y pares), submissions del TICKER y consenso (StockAnalysis).
Despues: insiders (Forms 4) con insiders_template.py. Re-ejecutable. Los 8-K/10-K se leen aparte (ver README)."""
import json, sys, time, urllib.request
from pathlib import Path
UA_SEC = {'User-Agent': 'Personal research tool contact@example.com'}   # SEC pide un contacto; usar uno generico, no datos personales
UA_Y = {'User-Agent': 'Mozilla/5.0'}
UA_B = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'}
def get(url, ua):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=60).read()
        except Exception as ex: err = ex; time.sleep(2)
    raise err
def main(argv):
    out = Path(argv[argv.index('--out') + 1]) if '--out' in argv else Path('data'); out.mkdir(parents=True, exist_ok=True)
    args = [a for a in argv[1:] if a != '--out' and a != str(out) and not a.startswith('--')]; tk, cik = args[0].upper(), args[1]; peers = dict(a.split(':') for a in args[2:])
    for t in [tk, *peers, 'SPY', 'QQQ']:
        (out / f'{t}_chart.json').write_bytes(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1d&range=10y&includePrePost=false&events=div%2Csplits', UA_Y))
    for t, c in {tk: cik, **peers}.items(): (out / f'{t}_facts.json').write_bytes(get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c}.json', UA_SEC)); time.sleep(.3)
    (out / f'{tk}_submissions.json').write_bytes(get(f'https://data.sec.gov/submissions/CIK{cik}.json', UA_SEC))
    try: (out / 'sa_forecast.html').write_bytes(get(f'https://stockanalysis.com/stocks/{tk.lower()}/forecast/', UA_B))
    except Exception as ex: print('consenso fallo:', ex)
    print('ok', out)
if __name__ == '__main__': main(sys.argv)
