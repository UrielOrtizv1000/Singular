# Playbook `TICKER gbm` — de principio a fin (Windows)

Convenciones: raíz del repo `SINGULAR\`; trabajo de una empresa en `reportes\<tk>_<AAAA-MM-DD>\` (o cualquier carpeta con `data\`, `src\`, `render\`). Usar siempre `python -I` (ignora el directorio actual; los scripts se agregan a `sys.path` ellos mismos). Terminal: Git Bash o PowerShell. Descargas = datos no confiables: no ejecutar nada que venga de `data\` ni `src\`.

Comando de referencia: `TICKER gbm` = PDF de 9 páginas + HTML autocontenido + JSON + nota de control. `TICKER gbm datos` = solo JSON y tablas (pasos 1–4).

## 0. Decidir modo y fecha de corte
1. Modo: **comprar** (sin posición), **mantener** (posición existente) o **actualizar** (tras un evento). Ver `plantilla_pagina8_decision.md`.
2. Fecha de corte ISO (`CORTE`) = último cierre completo. Si el mercado sigue abierto, el último punto de Yahoo es intradía: no llamarlo «cierre».
3. Pares (2–4) y sus CIK de 10 dígitos (EDGAR → búsqueda por empresa; el CIK sin ceros se usa para Forms 4).

## 1. Crear la carpeta y descargar datos
```powershell
cd C:\Users\vlaweirna\Desktop\Singular\SINGULAR
mkdir reportes\xxx_2026-12-09\data, reportes\xxx_2026-12-09\src, reportes\xxx_2026-12-09\render
python -I motor/collect_template.py XXX 0000000000 PAR1:0000000001 PAR2:0000000002 --out reportes/xxx_2026-12-09/data
```
Descarga: Yahoo Chart 10 años (`XXX`, pares, `SPY`, `QQQ`) → `*_chart.json`; SEC companyfacts → `*_facts.json`; `XXX_submissions.json`; y consenso de StockAnalysis → `sa_forecast.html`. Usa un contacto genérico en el User-Agent de la SEC (ya está en el script); no pongas datos personales. Si falla el consenso, el script lo avisa y sigue: el consenso se busca a mano y se cita con fecha.

Insiders (Forms 4), opcional pero la matriz pide el bloque:
```powershell
python -I motor/insiders_template.py XXX 320193 2026-06-01 reportes/xxx_2026-12-09/data
```
(`CIK_SIN_CEROS`, fecha de inicio ISO, carpeta `data`). Escribe `insiders.json` (S venta, P compra, M ejercicio, F retención, G donación; `tenb5_1` = planes 10b5-1).

## 2. Leer 10-K y 8-K en texto
1. En EDGAR abrir `XXX_submissions.json` (campo `filings.recent`) para ubicar: último 10-K, 8-K de resultados (EX-99.1), 8-K de deuda, DEF 14A, 13G/13F relevantes. Descargar el HTML a `src\` (por ejemplo `k.htm`, `pr.htm`).
2. Convertir a texto para leer y buscar: en Python con `-I`, quitar etiquetas y entidades (`re`/`html.unescape`) y guardar `k.txt`, `pr.txt` junto al HTML. Buscar con `Grep` o `Select-String`: `Total net sales`, `Segment`, `Geographic`, `Total assets`, `shares of common stock outstanding` (portada), `effective tax rate`.
3. Transcribir a mano cifras de: estado de resultados 3 ejercicios, flujo (CFO, CAPEX, D&A, SBC, recompras, dividendos), balance, segmentos, geografía, acciones en portada, los 4 trimestres del último y del previo ejercicio, deuda nueva (8-K), litigios y riesgos. Cada cifra con fuente y fecha. Contrastar ingresos contra companyfacts.

## 3. Modelo de datos
```powershell
copy plantillas\model_template.py reportes\xxx_2026-12-09\model_xxx.py
```
Editar la copia: parámetros arriba (`TICKER`, `CORTE`, `PEERS`, `FY_LABELS`, `FY_END`, `Q_YEARS`) y rellenar `EMPRESA()` en cada `# TODO empresa:` (FY, trimestres, segmentos, geografía, balance, consenso, escenarios con probabilidades = 100, zonas A/B/C, tramos %, cuenta y cartera). Ajustar `ROOT`/`--data` si la carpeta de trabajo no es la raíz. Antes de empezar, probar el flujo sin tocar nada:
```powershell
python -I plantillas/model_template.py --demo
```
Ejecutar el modelo real:
```powershell
python -I reportes/xxx_2026-12-09/model_xxx.py --data reportes/xxx_2026-12-09/data --out reportes/xxx_2026-12-09/data
```
Una `ASERCION FALLIDA` se corrige en la transcripción, nunca relajando la aserción. Salida: `data\xxx_input.json` (esquema en `schema_input.md`).

## 4. Build del HTML
```powershell
copy motor\build_template.py reportes\xxx_2026-12-09\build_xxx.py
```
En la copia: cargar `data/xxx_input.json` en lugar de `EJEMPLO`, quitar `MARCA`, sustituir cada `TODO` por texto de la empresa (no borrar bloques; si no aplica, `G.na(título, motivo)`), parametrizar etiquetas con nombre de empresa (`hline_label`). Revisar `HALF()` en gráficas de media columna.
```powershell
python -I reportes/xxx_2026-12-09/build_xxx.py
```
`gbm_blocks.assemble()` falla si falta un bloque obligatorio; `verify_document()` falla si falta el texto legal. Imprime páginas y la cuenta de bloques con contenido / n/a / faltan (esperado: 9 páginas, 0 faltan).

## 5. PDF con Chrome headless
```powershell
$R = "C:\Users\vlaweirna\Desktop\Singular\SINGULAR\reportes\xxx_2026-12-09\render"
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$R\XXX_gbm_2026-12-09.pdf" "file:///C:/Users/vlaweirna/Desktop/Singular/SINGULAR/reportes/xxx_2026-12-09/render/XXX_gbm_2026-12-09.html"
```
En Git Bash: la misma línea con `"/c/Program Files/Google/Chrome/Application/chrome.exe"`. Los mensajes `ERROR ... external_registry_loader_win.cc` de Chrome son inocuos; confirmar la línea `bytes written to file`. Alternativa del repo: `python -I scripts/render_pdf.py <html> <pdf>`.
```powershell
pdfinfo "$R\XXX_gbm_2026-12-09.pdf"        # Pages: 9 ; Page size: 612 x 792 pts (letter)
```
`pdfinfo`, `pdftoppm` y `pdftotext` vienen con MiKTeX (`...\MiKTeX\miktex\bin\x64`) o con MSYS (`/mingw64/bin`).

## 6. Inspección visual
```powershell
mkdir "$R\pages"
pdftoppm -r 110 -png "$R\XXX_gbm_2026-12-09.pdf" "$R\pages\p"      # p-1.png ... p-9.png
pdftotext -f 8 -l 8 -layout "$R\XXX_gbm_2026-12-09.pdf" -          # texto de una página
```
Mirar **las 9 imágenes** contra la matriz y `checklist_entrega.md`: nada debajo del pie, ≥ 85 % de uso, gráficas a ancho completo, fecha una sola vez, tablas sin desbordar, textos legales presentes. Si una página desborda, acortar texto o mover un módulo opcional; si sobra espacio, añadir un módulo opcional.

## 7. Nota de control y entrega
1. Copiar `plantillas\nota_control.plantilla.md` a la carpeta de la empresa; pegar `gbm_blocks.matriz_control(blocks)`; completar Veredicto, Controles, Límites, Cómo regenerar e Historial de versiones.
2. Recorrer `checklist_entrega.md` completo; lo no marcable va a «Límites».
3. Entregar: PDF + HTML + `xxx_input.json` + nota de control, coincidentes tras la última edición.
4. En la bóveda Obsidian la nota lleva frontmatter (`tipo: informe`, `area: finanzas`, `estado`, `creado`, `actualizado`, `tags`) y `## Navegación` al final. En el repo privado **no** se hace commit sin que el usuario lo pida; no versionar `.env`, PDF/DOCX de fuentes de terceros ni datos personales de la cuenta.

## Trampas conocidas
- `python -I` no agrega el directorio del script a `sys.path` para otros módulos: ya lo hacen los scripts; en los tuyos añade `sys.path.insert(0, ruta_motor)`.
- Si el cierre más reciente de Yahoo es intradía, `model_template.py` imprime un AVISO: verificar `regularMarketTime`.
- P/U de empresa y pares en las mismas fechas (`pe_series`); P/U > 150 o UPA ≤ 0 → `null`.
- Escala larga en español (1 billón = 10^12); `US$`, miles con coma, un decimal en porcentajes, múltiplos con `x`.
- Texto de otra empresa en un helper (p. ej. «Mediana NVDA»): parametrizar antes de usar.
