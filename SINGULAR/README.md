# Singular — motor de reportes tipo "TICKER gbm"

Motor en Python (solo libreria estandar) que genera reportes de inversion de 9 paginas (47 bloques obligatorios): Python -> HTML/SVG -> Chrome headless -> PDF carta (612x792 pt). Incluye un reporte **EJEMPLO** con datos ficticios.

> Uso personal y educativo. **No es asesoramiento financiero**, fiscal ni legal. El formato esta inspirado en reportes de analisis tipo GBM Research; **no es un reporte de GBM** ni esta afiliado a GBM.

## Estructura

| Carpeta | Contenido |
|---|---|
| `motor/` | gbm_lib, gbm_model, gbm_blocks, build/collect/insiders templates |
| `graficas/` | generadores de graficas SVG y galeria |
| `plantillas/` | plantillas de modelo y build por empresa |
| `ejemplos/` | reportes de ejemplo (EJEMPLO*.pdf versionables) |
| `docs/` | documentacion |
| `scripts/` | doctor, render_pdf, verificar_pdf, nuevo_reporte |
| `data/` | fuente `plex-400.woff2`; datos descargados (ignorados por git) |
| `reportes/` | reportes por empresa `<tk>_<fecha>/{data,src,render}` |

## Instalacion rapida

```bash
# Windows (PowerShell):  winget install Google.Chrome ; winget install oschwartz10612.Poppler
# Linux (Debian/Ubuntu): sudo apt install chromium poppler-utils python3-venv
# macOS:                 brew install --cask google-chrome ; brew install poppler
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -I scripts/doctor.py
```

Detalle y solucion de problemas: [docs/INSTALACION.md](docs/INSTALACION.md).

## Primer reporte en 5 minutos

```bash
make ejemplo            # Windows sin make: .\run.ps1 ejemplo
```
Genera `render/EJEMPLO_gbm.html`, `render/EJEMPLO_gbm.pdf` y verifica 9 paginas 612x792 sin desbordes. Para una empresa real:
`python -I scripts/nuevo_reporte.py AAPL 0000320193 MSFT GOOGL` y seguir los pasos que imprime.
`make doctor`, `make galeria`, `make limpiar` completan los targets.

## Documentacion

- [Arquitectura](docs/ARQUITECTURA.md) · [Flujo de trabajo](docs/FLUJO.md) · [Subagentes](docs/SUBAGENTES.md) · [Instalacion](docs/INSTALACION.md)
- Licencias y terceros: [LICENSE-NOTES.md](LICENSE-NOTES.md)

Los datos de terceros (SEC, Yahoo, StockAnalysis/S&P Global) no se redistribuyen; se descargan localmente.
