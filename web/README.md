# Singular Web

Sitio de reportes de acciones (diseño *Singular*) con **backend propio** y datos reales de los análisis de la bóveda.

```
singular-web/
  frontend/   React + Vite + TypeScript (diseño Singular, Geist empaquetada, sin peticiones externas)
  backend/    Node 24 sin dependencias: API + SQLite integrado (node:sqlite) + sirve el frontend
  engine/     export_reports.py: convierte las salidas del motor de la bóveda a report.json
  reports/    <TICKER>_<AAAA-MM-DD>/report.json  (semillas: NVDA v2/v3, GOOG, UBER, NFLX, MELI, AAPL)
  Dockerfile, docker-compose.yml
```

## Despliegue (Docker)

```bash
docker compose up -d --build      # http://localhost:8790
```
`.env` (no se versiona) define `ADMIN_TOKEN`; sin él la API es de solo lectura. Los datos viven en el volumen `singular-data`.

## API

| Método | Ruta | Notas |
|---|---|---|
| GET | `/api/health` | estado y número de reportes |
| GET | `/api/reports` | todos los reportes `[{id, report}]` (gzip) |
| GET | `/api/reports/:id` | un reporte (`NFLX_2026-12-10`) |
| PUT | `/api/reports/:id` | crea/actualiza; `Authorization: Bearer $ADMIN_TOKEN`; valida forma e id |
| DELETE | `/api/reports/:id` | mismo token |

Al arrancar, el backend siembra la base con `reports/*/report.json`. El navegador vuelve a validar cada reporte (73 bloques, PO = UPA × múltiplo, capitalización) con `frontend/src/core`.

## Agregar o actualizar un reporte

```bash
python -I engine/export_reports.py            # lee el motor de la bóveda y reescribe reports/
node frontend/scripts/verificar.mjs reports   # mismas comprobaciones que el navegador
docker compose up -d --build                  # o: curl -X PUT con el token
```
Agrega la tupla del nuevo reporte en `REPORTES` de `engine/export_reports.py`.

## Desarrollo

```bash
cd backend && PORT=8790 node src/server.mjs
cd frontend && npm install && npm run dev      # 5173, /api → 8790 (API_URL para cambiarlo)
npm test (frontend, vitest)  ·  npm test (backend, node:test)
```

## Límites conocidos

- NVDA y MELI vienen de la plantilla anterior del motor: 8–9 bloques salen como «n/a con motivo» y el reporte lo dice.
- Tramos de entrada: el plan de la bóveda los expresa como % de la posición, no de la cuenta; `pct_cuenta` es `null` salvo en NVDA. Donde el plan no da el límite inferior de un tramo, queda `null` (sin inventar).
- MSFT (reporte de 2026-12-04) usa un formato previo al contrato y no está incluido; ZETA no tiene reporte.
- Es análisis personal y educativo; no es asesoramiento financiero. Contiene posiciones y planes personales: no lo publiques en internet sin decidirlo antes.
