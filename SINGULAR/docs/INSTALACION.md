# Instalacion

Requisitos: Python >= 3.10, Chrome/Chromium/Edge, poppler (`pdfinfo`, `pdftoppm`), `pdfplumber`. Validar con `python -I scripts/doctor.py`.

## Windows
```powershell
winget install Python.Python.3.12 Google.Chrome oschwartz10612.Poppler
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt        # o requirements.lock.txt para versiones exactas
.\run.ps1 doctor ; .\run.ps1 ejemplo
```
Poppler: agrega su carpeta `bin` al PATH (MiKTeX tambien trae pdftoppm/pdfinfo). Edge sirve en lugar de Chrome.

## Linux (Debian/Ubuntu)
```bash
sudo apt install python3-venv chromium poppler-utils    # o google-chrome-stable
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
make doctor && make ejemplo
```
Fedora: `dnf install chromium poppler-utils`. Como root o en contenedor, render_pdf.py ya agrega `--no-sandbox` en Linux.

## macOS
```bash
brew install python poppler ; brew install --cask google-chrome
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
make doctor && make ejemplo
```

## Variables
- `CHROME_PATH`: ruta del ejecutable de Chrome/Chromium/Edge (tiene prioridad).
- `PYTHONIOENCODING=utf-8`: salida UTF-8 en consolas Windows.
- `PY`: interprete para make / run.ps1 (por defecto `python`).

## Solucion de problemas
- **Chrome no encontrado**: instala Chrome/Edge o exporta `CHROME_PATH` (`$env:CHROME_PATH="C:\...\chrome.exe"`).
- **pdfinfo/pdftoppm faltan**: instala poppler (ver arriba) y reabre la terminal para refrescar el PATH.
- **UnicodeEncodeError en Windows**: `set PYTHONIOENCODING=utf-8` (PowerShell: `$env:PYTHONIOENCODING='utf-8'`) o `sys.stdout.reconfigure(encoding='utf-8')`. Los scripts de `scripts/` ya lo hacen.
- **`python -I` no incluye el cwd**: con `-I` ni el directorio actual ni PYTHONPATH estan en sys.path. Los scripts del proyecto insertan su propia carpeta; si escribes uno nuevo, haz `sys.path.insert(0, str(Path(__file__).resolve().parent))`. Las rutas relativas (p. ej. `render/`) si dependen del cwd: ejecuta desde la raiz.
- **PDF no se genera / queda en blanco**: cierra Chrome abierto con el mismo perfil, o prueba otra ruta de salida sin espacios.
- **Avisos "FontBBox" de pdfminer**: inofensivos; verificar_pdf.py los silencia.
