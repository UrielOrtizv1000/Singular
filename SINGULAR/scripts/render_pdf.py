"""HTML -> PDF con Chrome headless. Uso: python -I scripts/render_pdf.py entrada.html [salida.pdf]"""
import sys, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from _common import utf8, find_chrome
utf8()
def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    src = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.with_suffix('.pdf')
    ch = find_chrome()
    if not ch: sys.exit('Chrome/Chromium/Edge no encontrado. Define CHROME_PATH (ver docs/INSTALACION.md).')
    prof = Path(os.environ.get('TEMP', '/tmp')) / 'singular_chrome_profile'
    cmd = [ch, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', *(['--no-sandbox'] if sys.platform.startswith('linux') else []),
           f'--user-data-dir={prof}', f'--print-to-pdf={out}', src.as_uri()]
    if out.exists(): out.unlink()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not out.exists(): sys.exit(f'No se genero el PDF.\n{r.stderr[-600:]}')
    print(out, out.stat().st_size, 'bytes')
main()
