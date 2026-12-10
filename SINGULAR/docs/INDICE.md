# Índice

Estructura final del repositorio. Algunas carpetas las llenan otros agentes; los enlaces son relativos y pueden apuntar a contenido aún por crear.

## Raíz

| Ruta | Contenido |
|---|---|
| [`../README.md`](../README.md) | Presentación del proyecto y arranque rápido |
| [`../motor/`](../motor/) | Código del motor de reportes (Python estándar) |
| [`../graficas/`](../graficas/) | Catálogo de gráficas SVG y reglas de uso |
| [`../plantillas/`](../plantillas/) | Plantillas parametrizadas por modo y sector |
| [`../ejemplos/`](../ejemplos/) | Reportes de ejemplo ficticios o públicos (marca EJEMPLO) |
| [`../scripts/`](../scripts/) | Scripts de entorno, ejecución y render |
| [`../data/`](../data/) | Recursos compartidos |
| [`../reportes/`](../reportes/) | Un reporte por carpeta `<empresa>_<fecha>/` (datos, modelo, build, render) |
| [`./`](./) | Esta documentación |

## `motor/`

| Archivo | Una línea |
|---|---|
| [`collect_template.py`](../motor/collect_template.py) | Descarga Yahoo Chart, SEC companyfacts/submissions y consenso |
| [`insiders_template.py`](../motor/insiders_template.py) | Clasifica Forms 4 (venta, compra, 10b5-1) en `insiders.json` |
| [`gbm_model.py`](../motor/gbm_model.py) | Cálculo: técnico, retornos, beta, P/U, escenarios, zonas, Conviction Score |
| [`gbm_lib.py`](../motor/gbm_lib.py) | Gráficas SVG, tablas, plantilla de página y CSS |
| [`gbm_blocks.py`](../motor/gbm_blocks.py) | Matriz de 73 bloques, ensamblado con verificación y matriz de control |
| [`build_template.py`](../motor/build_template.py) | Esqueleto ejecutable con datos ficticios |

## `data/`

| Archivo | Una línea |
|---|---|
| [`plex-400.woff2`](../data/plex-400.woff2) | Fuente IBM Plex incrustada en el HTML |

## `docs/`

| Archivo | Una línea |
|---|---|
| [ARQUITECTURA.md](ARQUITECTURA.md) | Visión, flujo de datos, módulos, ledger, matriz, decisiones, incoherencias |
| [FLUJO.md](FLUJO.md) | Ciclo de vida, modos comprar/mantener/actualizar, versionado, nota de control |
| [METODO_ANALISIS.md](METODO_ANALISIS.md) | Filtro, score, valoración, escenarios, zonas, posición máxima, salidas, sesgos |
| [SUBAGENTES.md](SUBAGENTES.md) | Roles del equipo de IA, zonas de escritura, plantilla de brief y ejemplos |
| [GLOSARIO.md](GLOSARIO.md) | Términos financieros y del proyecto |
| [AGENTS.md](AGENTS.md) | Guía corta para un agente que abre el repo |
| [INDICE.md](INDICE.md) | Este índice |

## Por tarea

| Quiero… | Lee |
|---|---|
| Entender el sistema | [ARQUITECTURA.md](ARQUITECTURA.md) |
| Generar o actualizar un reporte | [FLUJO.md](FLUJO.md) |
| Entender cómo se llega a una recomendación | [METODO_ANALISIS.md](METODO_ANALISIS.md) |
| Delegar trabajo a un agente | [SUBAGENTES.md](SUBAGENTES.md), [AGENTS.md](AGENTS.md) |
| Un término | [GLOSARIO.md](GLOSARIO.md) |
