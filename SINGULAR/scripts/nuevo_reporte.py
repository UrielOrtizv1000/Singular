"""Crea reportes/<tk>_<fecha>/{data,src,render} con las plantillas.
Uso: python -I scripts/nuevo_reporte.py TICKER CIK [PAR1 PAR2 ...]"""
import sys, os, shutil, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, utf8
utf8()
def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    tk, cik, pares = a[0].lower(), a[1].zfill(10), [p.upper() for p in a[2:]]
    dest = ROOT / 'reportes' / f'{tk}_{datetime.date.today().isoformat()}'
    if dest.exists(): sys.exit(f'Ya existe {dest}')
    for d in ('data', 'src', 'render'): (dest / d).mkdir(parents=True)
    copiados = []
    for d in ('plantillas', 'motor'):
        base = ROOT / d
        if not base.exists(): continue
        for f in sorted(base.glob('*.py')):
            if f.name.startswith(('model_template', 'build_template', 'collect_template', 'insiders_template')) or (d == 'plantillas'):
                t = dest / 'src' / f.name
                if not t.exists(): shutil.copy2(f, t); copiados.append(f'{d}/{f.name}')
    for f in ('gbm_lib.py', 'gbm_model.py', 'gbm_blocks.py'):
        if (ROOT / 'motor' / f).exists() and not (dest / 'src' / f).exists(): shutil.copy2(ROOT / 'motor' / f, dest / 'src' / f); copiados.append('motor/' + f)
    (dest / 'data' / 'config.json').write_text(json.dumps({'ticker': tk.upper(), 'cik': cik, 'pares': pares}, indent=2), encoding='utf-8')
    rel = dest.relative_to(ROOT)
    print(f'Creado {rel}\nCopiados: ' + ', '.join(copiados) + f'''

Siguientes pasos (desde {rel}):
 1. python -I src/collect_template.py   # descarga datos (SEC/Yahoo) a data/ ; usa ticker {tk.upper()} y CIK {cik}
 2. python -I src/insiders_template.py
 3. Escribe src/model_{tk}.py y data/{tk}_input.json (esquema EJEMPLO en build_template.py)
 4. Renombra build_template.py -> build_{tk}.py, sustituye EJEMPLO por tus datos y cada TODO
 5. python -I src/build_{tk}.py ; python -I ../../scripts/render_pdf.py render/{tk.upper()}_gbm.html
 6. python -I ../../scripts/verificar_pdf.py render/{tk.upper()}_gbm.pdf --png''')
main()
