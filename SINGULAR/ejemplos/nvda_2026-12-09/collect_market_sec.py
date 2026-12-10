# -*- coding: utf-8 -*-
"""Descarga datos primarios para NVDA gbm (corte 2026-12-09): precios Yahoo Chart y SEC companyfacts.
Salida: data/*.json (relativa a este archivo). Re-ejecutable."""
import json, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE/'data'; D.mkdir(exist_ok=True)
UA_SEC = {'User-Agent': 'Personal research tool contact@example.com'}
UA_Y = {'User-Agent': 'Mozilla/5.0'}
def get(url, ua):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=60).read()
        except Exception as ex:
            err = ex; time.sleep(2)
    raise err
for t in ['NVDA', 'AMD', 'AVGO', 'MSFT', 'SPY', 'SOXX']:
    raw = get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1d&range=10y&includePrePost=false&events=div%2Csplits', UA_Y)
    (D/f'{t}_chart.json').write_bytes(raw)
import sys
if len(sys.argv)>1 and sys.argv[1]=='charts':
    print('charts only'); sys.exit()
for name, cik in [('NVDA', '0001045810'), ('AMD', '0000002488'), ('AVGO', '0001730168'), ('MSFT', '0000789019')]:
    (D/f'{name}_facts.json').write_bytes(get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json', UA_SEC))
    time.sleep(0.3)
(D/'NVDA_submissions.json').write_bytes(get('https://data.sec.gov/submissions/CIK0001045810.json', UA_SEC))
print('ok')
