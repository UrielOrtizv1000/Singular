# Vboveda Research — sitio estático de reportes

Sustituye los PDF de 9 páginas por un sitio estático (React 18 + TypeScript + Vite) que lee archivos JSON versionados en el repositorio. Sin backend, base de datos, login, telemetría ni peticiones externas: la tipografía (IBM Plex Sans) se empaqueta con `@fontsource`.

> Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.
> Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.

## Uso

```bash
npm install && npm run dev      # http://localhost:5173
npm test                        # Vitest: cargador, verificación de bloques, aritmética, formatos
npm run build                   # dist/
BASE_PATH=/mi-repo/ npm run build   # GitHub Pages (ruta base configurable)
```

## Agregar un reporte

1. Crea la carpeta `reports/<TICKER>_<AAAA-MM-DD>/` (p. ej. `reports/NVDA_2026-12-09/`).
2. Copia ahí el `report.json` que exporta el motor.
3. `npm run build` (o deja corriendo `npm run dev`). El índice lo muestra solo.

Dos carpetas del mismo ticker forman el **historial de versiones**. Si el JSON no tiene `meta`, `data` o `blocks`, o la carpeta está mal nombrada, el índice lo lista como error en lugar de romperse. Si faltan bloques obligatorios, la tarjeta y el panel «Verificación» lo avisan.

## Contrato `report.json`

```jsonc
{
  "meta":   { "ticker", "empresa", "fecha_corte", "modo": "comprar|mantener|actualizar", "version", "veredicto", "perspectiva", "cambio?", "ejemplo?" },
  "data":   { "meta", "market", "technical", "financials", "history", "scenarios", "entry", "score", "portfolio", "tablas" },
  "blocks": { "1.titular": { "titulo": "…", "texto": "markdown", "estado": "ok" } ,
              "5.banda_marca": { "titulo": "…", "texto": "", "estado": "n/a", "motivo": "…" } }
}
```

Tipos completos en `src/types.ts`. Reglas:

- **Cifras solo en `data`.** Porcentajes como fracción (`0.318` = 31.8 %). La interfaz no escribe cifras a mano.
- **`null` = «sin dato».** Nunca se interpola ni se rellena con 0 (las líneas de las gráficas se cortan).
- Cada sección de `data` y cada tabla llevan `fuente`, `fecha` y `origen` (`declarado`, `guia`, `consenso`, `estimacion`, `calculo`, `mercado`); el sitio lo muestra como una etiqueta discreta con glifo (no solo color).
- `data.tablas["<pagina>.<bloque>"]` son tablas de presentación con `columnas`, `formatos` por columna y `filas`.
- Los 73 bloques obligatorios están en `src/core/blocks.js`. Un bloque `n/a` muestra su título y «n/a: motivo».

## Qué calcula el navegador

- `PO = UPA × múltiplo`, `potencial = PO / precio − 1`, `capitalización = acciones × precio` (tolerancias 0.5 %, 0.1 pp, 0.5 %). Si no coinciden se muestra la discrepancia junto al valor declarado; no se corrige.
- Matriz de sensibilidad, valuación inversa, retorno por precio, P×I, retorno esperado (exige que las probabilidades sumen 100 %), score total, mediana histórica de P/U, suma de tramos frente a posición máxima.

## Estructura

```
reports/                 report.json por carpeta (EJEMPLO_* = datos ficticios)
src/core/*.js            lógica pura y compartida: formatos, catálogo de bloques, cargador,
                         verificación, aritmética, markdown, escenas SVG y modelo de vista
src/components/*.tsx     índice, reporte, bloque, gráficas (SVG propio, sin librerías)
src/types.ts             contrato TypeScript
```

`src/core` está en JavaScript con JSDoc para que el prototipo de diseño (`Vboveda Research.dc.html`, fuera de esta carpeta) lo importe tal cual en el navegador sin compilar. TypeScript lo consume con `allowJs`.

## Accesibilidad e impresión

Navegación con teclado (enlace «Saltar al contenido», foco visible, panel con Esc), contraste AA en ambos temas, estados con glifo además de color (✓ / ⊘ n/a / ✗, ▲ ● ▼, tramas para estimaciones). «Hojas» muestra cada sección como una hoja carta; «Imprimir / PDF» usa la hoja de estilos de impresión (una sección por página).

## Pendiente del lado del motor

El motor hoy guarda las cifras en `data/<tk>_input.json`, pero el texto editorial está dentro de `build_<tk>.py`. Para alimentar este sitio hay que exportar también `blocks` y escribir un `report.json` por reporte con la forma de arriba (ver `reports/EJEMPLO_2026-12-09/report.json`).
