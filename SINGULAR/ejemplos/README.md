# Ejemplos reales (reportes 2026-12-09)

Tres reportes completos construidos con este motor, con su código (`model_*.py`, `build_*.py`, recolección) y el PDF final. Son referencia de cómo se escribió cada bloque; no los copies para otra empresa: parte de `../motor/build_template.py` (ver `../docs/FLUJO.md`).

- `aapl_2026-12-09/` — modo comprar (ESPERAR): mapa de entrada, retorno por precio, posición máxima. Referencia más completa (v2.3).
- `nvda_2026-12-09/` — modo actualizar tras un 10-Q.
- `meli_2026-12-09/` — modo mantener, fintech/crédito.

Los datos descargados de terceros (SEC, Yahoo, consenso) no se incluyen; se regeneran con `../motor/collect_template.py`. Los scripts conservan rutas relativas de la bóveda original y pueden requerir ajustes.
