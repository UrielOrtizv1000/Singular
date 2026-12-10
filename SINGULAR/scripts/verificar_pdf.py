"""Verifica el PDF: 9 paginas 612x792 y ningun texto desbordando el pie (top>=752 fuera del pie).
Uso: python -I scripts/verificar_pdf.py archivo.pdf [--png] [--paginas 9]"""
import sys, subprocess, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from _common import utf8, find_tool
utf8(); import logging; logging.getLogger('pdfminer').setLevel(logging.ERROR)
def main():
    a = sys.argv[1:]
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    pdf = Path(a[0]); npag = int(a[a.index('--paginas') + 1]) if '--paginas' in a else 9; ok = True
    if not find_tool('pdfinfo'): sys.exit('pdfinfo no encontrado (instala poppler; ver docs/INSTALACION.md)')
    info = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True).stdout
    pages = int(re.search(r'Pages:\s+(\d+)', info).group(1)); size = re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info)
    w, h = float(size.group(1)), float(size.group(2))
    good = pages == npag and round(w) == 612 and round(h) == 792
    print(f'pdfinfo: {pages} paginas, {w:g}x{h:g} pt ->', 'OK' if good else f'FALLA (esperado {npag} pag, 612x792)'); ok &= good
    try: import pdfplumber
    except ImportError: sys.exit('pdfplumber no instalado: pip install -r requirements.txt')
    with pdfplumber.open(pdf) as d:
        for i, p in enumerate(d.pages, 1):
            words = p.extract_words()
            body = [x for x in words if x['top'] < 752]
            over = [x for x in words if x['top'] >= 752 and x['bottom'] > p.height]
            mb = max((x['bottom'] for x in body), default=0)
            foot = [x for x in words if x['top'] >= 752]
            print(f'  p{i}: max bottom (cuerpo) = {mb:.1f}; palabras en zona de pie = {len(foot)}' + ('  <-- DESBORDE' if over else ''))
            ok &= not over
    if '--png' in a:
        if not find_tool('pdftoppm'): sys.exit('pdftoppm no encontrado')
        outdir = pdf.parent / 'png'; outdir.mkdir(exist_ok=True)
        subprocess.run(['pdftoppm', '-r', '110', '-png', str(pdf), str(outdir / pdf.stem)], check=True); print('PNG en', outdir)
    print('RESULTADO:', 'OK' if ok else 'FALLA'); sys.exit(0 if ok else 1)
main()
