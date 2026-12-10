"""Diagnostico del entorno. Uso: python -I scripts/doctor.py [--net]"""
import sys, subprocess, importlib.util, urllib.request
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from _common import ROOT, utf8, find_chrome, find_tool
utf8()
OS = 'win' if sys.platform.startswith('win') else 'mac' if sys.platform == 'darwin' else 'linux'
HOW = {
 'chrome': {'win': 'winget install Google.Chrome   (o instala Edge) ; o define CHROME_PATH', 'mac': 'brew install --cask google-chrome ; o define CHROME_PATH', 'linux': 'sudo apt install chromium (o google-chrome-stable) ; o define CHROME_PATH'},
 'poppler': {'win': 'winget install oschwartz10612.Poppler  (o scoop install poppler; o MiKTeX ya trae pdftoppm) y agrega bin/ al PATH', 'mac': 'brew install poppler', 'linux': 'sudo apt install poppler-utils'},
 'pdfplumber': {'win': 'pip install -r requirements.txt', 'mac': 'pip install -r requirements.txt', 'linux': 'pip install -r requirements.txt'},
}
fails = 0
def row(ok, name, detail, key=None, required=True):
    global fails
    tag = 'OK ' if ok else ('FALTA' if required else 'aviso')
    print(f'[{tag:5}] {name}: {detail}')
    if not ok:
        if required: fails += 1
        if key: print(f'         -> {HOW[key][OS]}')
v = sys.version_info
row(v >= (3, 10), 'Python >= 3.10', f'{v.major}.{v.minor}.{v.micro}')
ch = find_chrome(); row(bool(ch), 'Chrome/Chromium/Edge', ch or 'no encontrado', 'chrome')
for t in ('pdftoppm', 'pdfinfo'):
    p = find_tool(t); row(bool(p), t, p or 'no encontrado', 'poppler')
row(importlib.util.find_spec('pdfplumber') is not None, 'pdfplumber', 'importable' if importlib.util.find_spec('pdfplumber') else 'no instalado', 'pdfplumber')
f = ROOT / 'data' / 'plex-400.woff2'; row(f.exists(), 'fuente data/plex-400.woff2', f'{f.stat().st_size} bytes' if f.exists() else 'no existe')
if True:  # solo informativo
    for u in ('https://www.sec.gov', 'https://query1.finance.yahoo.com'):
        try:
            urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'singular-doctor contacto@example.com'}), timeout=4); r = 'accesible'
        except urllib.error.HTTPError as e: r = f'accesible (HTTP {e.code})'
        except Exception as e: r = f'sin acceso ({type(e).__name__})'
        row(r.startswith('accesible'), 'internet ' + u, r, required=False)
print('\nTodo listo.' if not fails else f'\n{fails} requisito(s) faltan. Ver docs/INSTALACION.md')
sys.exit(1 if fails else 0)
