# Cómo trabajar en este repositorio

- **Ramas:** prefijos `feat/`, `fix/`, `docs/`, `chore/`; ramas efímeras. `main` solo recibe cambios por pull request.
- **Commits:** atómicos, firmados y en formato Conventional Commits (`feat:`, `fix:`, `docs:`…). El mensaje explica el porqué. Referencia Issues con `Refs #n`; usa `Closes #n` solo si el cambio los completa.
- **Pull requests:** pequeños (≲ 400 líneas) y con la plantilla de `.github/`.
- **Antes de abrir el PR:**
  - Motor: `cd SINGULAR && .\run.ps1 ejemplo` (o `make ejemplo`) debe terminar en `RESULTADO: OK`.
  - Frontend: `cd frontend && npm run lint && npm test && npm run build`.
- **Reglas de producto:** no presentar estimaciones como certezas; los datos faltantes se muestran como «sin dato»; los ejemplos sintéticos se etiquetan como tales; sin telemetría ni envío de datos privados.
- **Estándar del reporte:** cualquier cambio en la estructura de 9 páginas o en la matriz de bloques se registra primero en `SINGULAR/plantillas/estandar_v2_3.md` con fecha y versión.
