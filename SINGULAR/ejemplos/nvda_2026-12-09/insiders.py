# -*- coding: utf-8 -*-
"""Clasifica Forms 4 de NVDA desde 2026-08-15 (SEC EDGAR). Salida data/insiders.json"""
import json, re, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = HERE/'data'
UA = {'User-Agent': 'Personal research tool contact@example.com'}
sub = json.load(open(D/'NVDA_submissions.json')); r = sub['filings']['recent']
out = []
for i, f in enumerate(r['form']):
    if f != '4' or r['filingDate'][i] < '2026-08-15': continue
    acc = r['accessionNumber'][i].replace('-', ''); doc = r['primaryDocument'][i].split('/')[-1]
    url = f'https://www.sec.gov/Archives/edgar/data/1045810/{acc}/{doc}'
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
    except Exception as ex:
        out.append({'filed': r['filingDate'][i], 'error': str(ex), 'url': url}); continue
    root = ET.fromstring(raw)
    owner = root.findtext('.//reportingOwnerId/rptOwnerName')
    rel = root.find('.//reportingOwnerRelationship')
    role = ','.join(k for k in ['isDirector', 'isOfficer', 'isTenPercentOwner'] if rel is not None and (rel.findtext(k) or '') in ('1', 'true')) + ' ' + (rel.findtext('officerTitle') or '' if rel is not None else '')
    foot = ' '.join((x.text or '') for x in root.iter('footnote'))
    p10 = bool(re.search(r'10b5-1', foot))
    for tr in root.findall('.//nonDerivativeTransaction'):
        out.append({'filed': r['filingDate'][i], 'owner': owner, 'role': role.strip(), 'date': tr.findtext('.//transactionDate/value'),
                    'code': tr.findtext('.//transactionCoding/transactionCode'),
                    'shares': float(tr.findtext('.//transactionShares/value') or 0), 'price': float(tr.findtext('.//transactionPricePerShare/value') or 0),
                    'ad': tr.findtext('.//transactionAcquiredDisposedCode/value'), 'tenb5_1': p10, 'url': url})
    time.sleep(0.2)
(D/'insiders.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
buys = [x for x in out if x.get('code') == 'P']; sells = [x for x in out if x.get('code') == 'S']
print(len(out), 'transacciones; compras abiertas:', len(buys), 'ventas:', len(sells))
for x in sells: print(x['filed'], x['owner'], x['role'][:30], x['date'], x['shares'], x['price'], '10b5-1' if x['tenb5_1'] else '')
