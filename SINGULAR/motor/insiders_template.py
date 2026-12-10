# -*- coding: utf-8 -*-
"""Clasifica los Forms 4 de un TICKER desde una fecha (SEC EDGAR). Uso: python insiders_template.py TICKER CIK_SIN_CEROS DESDE(AAAA-MM-DD) DATA_DIR
Lee DATA_DIR/{TICKER}_submissions.json y escribe DATA_DIR/insiders.json (codigo S venta, P compra, M ejercicio, F retencion, G donacion; tenb5_1 = el footnote menciona 10b5-1)."""
import json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
tk, cik, since, D = sys.argv[1].upper(), sys.argv[2], sys.argv[3], Path(sys.argv[4]); UA = {'User-Agent': 'Personal research tool contact@example.com'}
r = json.load(open(D / f'{tk}_submissions.json'))['filings']['recent']; out = []
for i, f in enumerate(r['form']):
    if f != '4' or r['filingDate'][i] < since: continue
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['accessionNumber'][i].replace('-', '')}/{r['primaryDocument'][i].split('/')[-1]}"
    try: raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
    except Exception as ex: out.append({'filed': r['filingDate'][i], 'error': str(ex), 'url': url}); continue
    root = ET.fromstring(raw); owner = root.findtext('.//reportingOwnerId/rptOwnerName'); rel = root.find('.//reportingOwnerRelationship')
    role = ','.join(k for k in ['isDirector', 'isOfficer', 'isTenPercentOwner'] if rel is not None and (rel.findtext(k) or '') in ('1', 'true')) + ' ' + ((rel.findtext('officerTitle') or '') if rel is not None else '')
    p10 = bool(re.search(r'10b5-1', ' '.join((x.text or '') for x in root.iter('footnote'))))
    for tr in root.findall('.//nonDerivativeTransaction'):
        out.append({'filed': r['filingDate'][i], 'owner': owner, 'role': role.strip(), 'date': tr.findtext('.//transactionDate/value'), 'code': tr.findtext('.//transactionCoding/transactionCode'),
                    'shares': float(tr.findtext('.//transactionShares/value') or 0), 'price': float(tr.findtext('.//transactionPricePerShare/value') or 0), 'ad': tr.findtext('.//transactionAcquiredDisposedCode/value'), 'tenb5_1': p10, 'url': url})
    time.sleep(.2)
(D / 'insiders.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(out), 'transacciones')
