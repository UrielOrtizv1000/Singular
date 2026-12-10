# -*- coding: utf-8 -*-
"""Descarga datos primarios para AAPL gbm (corte 2026-12-09): precios Yahoo Chart, SEC companyfacts y consenso. Re-ejecutable."""
import json, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE/'data'; D.mkdir(exist_ok=True)
UA_SEC = {'User-Agent': 'Personal research tool contact@example.com'}
UA_Y = {'User-Agent': 'Mozilla/5.0'}
UA_B = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'}
def get(url, ua):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=60).read()
        except Exception as ex: err = ex; time.sleep(2)
    raise err
for t in ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'SPY', 'QQQ']:
    (D/f'{t}_chart.json').write_bytes(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1d&range=10y&includePrePost=false&events=div%2Csplits', UA_Y))
for name, cik in [('AAPL', '0000320193'), ('MSFT', '0000789019'), ('GOOGL', '0001652044'), ('AMZN', '0001018724')]:
    (D/f'{name}_facts.json').write_bytes(get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json', UA_SEC)); time.sleep(.3)
(D/'AAPL_submissions.json').write_bytes(get('https://data.sec.gov/submissions/CIK0000320193.json', UA_SEC))
try: (D/'sa_forecast.html').write_bytes(get('https://stockanalysis.com/stocks/aapl/forecast/', UA_B))
except Exception as ex: print('consenso fallo', ex)
print('ok')
