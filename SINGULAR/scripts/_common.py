"""Utilidades compartidas: raiz del proyecto, deteccion de Chrome y poppler."""
import os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def utf8():
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except Exception: pass

def find_chrome():
    env = os.environ.get('CHROME_PATH')
    if env and Path(env).exists(): return env
    cands = []
    if sys.platform.startswith('win'):
        for base in (os.environ.get('PROGRAMFILES'), os.environ.get('PROGRAMFILES(X86)'), os.environ.get('LOCALAPPDATA')):
            if not base: continue
            cands += [Path(base, 'Google/Chrome/Application/chrome.exe'), Path(base, 'Microsoft/Edge/Application/msedge.exe'), Path(base, 'Chromium/Application/chrome.exe')]
    elif sys.platform == 'darwin':
        cands += [Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'), Path('/Applications/Chromium.app/Contents/MacOS/Chromium'), Path('/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge')]
    for c in cands:
        if Path(c).exists(): return str(c)
    for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge', 'msedge'):
        p = shutil.which(n)
        if p: return p
    return None

def find_tool(name):
    return shutil.which(name)
