# Singular

Herramienta **local-first** para analizar empresas de EE. UU. y valorar inversiones con contexto histórico, salud del negocio y registro de decisiones. Pensada para un inversionista individual en México.

> Uso personal y educativo. **No es asesoramiento financiero**, fiscal ni legal. El formato de los reportes está inspirado en reportes de análisis tipo GBM Research; no es un reporte de GBM ni está afiliado a GBM.

## Qué hay en este repositorio

El repositorio reúne dos piezas con estados de madurez distintos. Esta tabla separa lo que **ya funciona** de lo que está **planeado**.

| Carpeta | Qué es | Estado |
|---|---|---|
| [`SINGULAR/`](SINGULAR/) | **Singular Research**: motor en Python (solo librería estándar) que convierte fuentes primarias (SEC/EDGAR, Yahoo Finance, consenso) en un reporte de 9 páginas: HTML/SVG → Chrome headless → PDF carta. Matriz de 73 bloques obligatorios verificada por código. | Funcional. Genera el reporte `EJEMPLO` con datos ficticios y tres reportes reales de referencia. |
| [`frontend/`](frontend/) | Prototipo visual del espacio de trabajo: lista de seguimiento, expediente por empresa (valuación, salud, situaciones análogas, tesis). React + TypeScript + Vite. | Solo visual. **Datos 100 % ficticios**, sin cálculos, backend, persistencia ni peticiones externas. |
| [`web/`](web/) | **Singular Web**: visor y API desplegable (Docker). Frontend React con el diseño Singular, backend Node sin dependencias (SQLite) y exportador que convierte las salidas del motor en `report.json`. Incluye NVDA, GOOG, UBER, NFLX, MELI y AAPL. | Funcional. Ver [`web/README.md`](web/README.md). Los reportes contienen datos de portafolio personal: mantener el repo privado. |
| [`PRODUCT.md`](PRODUCT.md) | Propósito, usuarios, principios y límites del producto. | Especificación; sus capacidades son objetivos, no funciones implementadas. |

Objetivo de integración (aún no hecho): que el frontend consuma los JSON que produce el motor, mediante el backend FastAPI planeado.

## Principios

- Separar el comportamiento del precio de la condición del negocio.
- Hacer visibles supuestos, fuentes, fechas y datos faltantes (**«sin dato»**, nunca interpolado).
- Mostrar valuaciones futuras como rangos y escenarios, no como una cifra única sin sustento.
- Mantener locales los datos privados de portafolio y diario; sin telemetría.
- Los ejemplos sintéticos se marcan como tales y no se confunden con datos de mercado.

## Estructura

```text
Singular/
├── README.md                  este archivo
├── PRODUCT.md                 especificación y límites del producto
├── CONTRIBUTING.md · SECURITY.md · .github/pull_request_template.md
├── SINGULAR/                  motor de reportes (Python)
│   ├── motor/                 gbm_lib · gbm_model · gbm_blocks · plantillas de collect/build/insiders
│   ├── plantillas/            estándar v2.3, playbook, checklist, esquema del JSON
│   ├── graficas/              generadores de gráficas SVG y galería
│   ├── ejemplos/              reportes reales de referencia (AAPL, NVDA, MELI) y su código
│   ├── docs/                  arquitectura, flujo, instalación, método, glosario
│   ├── scripts/               doctor · render_pdf · verificar_pdf · nuevo_reporte
│   └── data/                  fuente tipográfica y datos descargados (ignorados por git)
└── frontend/                  prototipo React + TypeScript + Vite (datos ficticios)
```

## Motor de reportes (`SINGULAR/`)

Requisitos: Python ≥ 3.10, Chrome/Chromium/Edge y poppler. Detalle por sistema en [`SINGULAR/docs/INSTALACION.md`](SINGULAR/docs/INSTALACION.md).

```powershell
cd SINGULAR
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\run.ps1 doctor
.\run.ps1 ejemplo      # genera render/EJEMPLO_gbm.pdf y verifica 9 páginas 612×792 pt
```

En Linux/macOS: `make doctor && make ejemplo`. Para una empresa real: `python -I scripts/nuevo_reporte.py TICKER CIK10 PAR:CIK` y seguir los pasos que imprime.

Flujo: `collect → model (JSON único de cifras) → build (73 bloques) → PDF → verificación`. El ensamblado **falla** si falta un bloque obligatorio. Más en [`ARQUITECTURA.md`](SINGULAR/docs/ARQUITECTURA.md) y [`FLUJO.md`](SINGULAR/docs/FLUJO.md).

## Prototipo visual (`frontend/`)

Requisitos: Node.js y npm.

```bash
cd frontend
npm install
npm run dev        # servidor de desarrollo
npm test           # Vitest + Testing Library
npm run lint       # oxlint
npm run build      # tsc -b && vite build
```

## Stack

| Parte | Tecnologías |
|---|---|
| Motor | Python (librería estándar), HTML/SVG generado por código, Chrome headless, `pdfplumber` solo para verificar el PDF |
| Frontend | React 18, TypeScript, Vite, Vitest, Testing Library, oxlint |
| Planeado | Python 3.12 + FastAPI como backend; persistencia local |

## Datos y licencias

- SEC EDGAR, Yahoo Finance y StockAnalysis/S&P Global **no se redistribuyen**: los scripts los descargan en la máquina de cada usuario (`SINGULAR/data/`, ignorado por git).
- Tipografía IBM Plex Sans bajo SIL OFL 1.1.
- Licencia del código: **pendiente de decisión**; mientras tanto, todos los derechos reservados. Ver [`SINGULAR/LICENSE-NOTES.md`](SINGULAR/LICENSE-NOTES.md).

## Documentación

[Arquitectura](SINGULAR/docs/ARQUITECTURA.md) · [Flujo](SINGULAR/docs/FLUJO.md) · [Método de análisis](SINGULAR/docs/METODO_ANALISIS.md) · [Glosario](SINGULAR/docs/GLOSARIO.md) · [Índice](SINGULAR/docs/INDICE.md)

## Autor

Uriel Ortiz — [github.com/UrielOrtizv1000](https://github.com/UrielOrtizv1000) · [urielortiz.xyz](https://urielortiz.xyz)
