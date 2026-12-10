<!--
PLANTILLA DE NOTA DE CONTROL. En el repositorio va tal cual (sin frontmatter). En la boveda Obsidian la nota lleva ESTE frontmatter
al inicio del archivo y la seccion final "## Navegacion":

---
tipo: informe
area: finanzas
estado: activo            # activo | borrador | archivado
creado: {{FECHA_CORTE}}
actualizado: {{FECHA_ACTUALIZACION}}
tags: [reporte, gbm-inspirado, {{TICKER_MINUSCULAS}}]
---
...
## Navegacion
- **Arriba:** [[Empresas]]   (o [[Finanzas]])
- **Relacionado:** [[Plantilla reporte GBM v2 - nueve paginas]], [[Plantillas de codigo reporte GBM]], [[Portafolio]]
- **Inicio:** [[Inicio]]

Reemplaza cada {{PLACEHOLDER}}; borra este comentario al terminar.
-->
# Control — {{TICKER}} gbm ({{FECHA_CORTE}})

## Veredicto

- **Reporte:** {{EMPRESA}} ({{TICKER}}) · modo {{MODO: comprar | mantener | actualizar}} · estandar v2.3 · corte {{FECHA_CORTE}}.
- **Decision del reporte:** {{DECISION: ESPERAR | COMPRAR | MANTENER | ...}}; PO 12 meses {{PO}} (UPA {{UPA_BASE}} x {{MULTIPLO}}x), potencial {{POTENCIAL}}%, retorno esperado ponderado {{RET_ESPERADO}}%.
- **Estado de entrega:** {{APROBADO | APROBADO CON LIMITES | NO APROBADO}} — 9 paginas carta, matriz {{N_OK}} con contenido / {{N_NA}} n/a / 0 faltan.
- Ninguna operacion ejecutada. Revision humana: {{HECHA | PENDIENTE}}.

## Matriz de bloques (v2.2/v2.3)

Pegar la salida de `gbm_blocks.matriz_control(blocks)`. Cada bloque: ✓ (con contenido) o n/a (con motivo en la fila).

{{MATRIZ_CONTROL}}

| Bloque n/a | Motivo |
|---|---|
| {{pag:bloque}} | {{motivo}} |

## Controles realizados

| Control | Resultado | Evidencia |
|---|---|---|
| 9 paginas carta vertical (612 x 792 pt) | {{OK}} | `pdfinfo` |
| Sin texto bajo la linea del pie (cada pagina) | {{OK}} | `pdftoppm -r 110` y revision visual de las 9 |
| Paginas con >= ~85% de uso del area de cuerpo | {{OK}} | revision visual |
| Aserciones aritmeticas del modelo (segmentos, geografia, trimestres = ano, balance, capitalizacion = precio x acciones, PO = UPA x multiplo, probabilidades = 100, tramos = maximo) | {{OK}} | `python -I model_{{tk}}.py` sin errores |
| JSON, tablas y graficas coinciden | {{OK}} | comparacion `data/{{tk}}_input.json` vs HTML |
| Textos obligatorios (marca IA/GBM y declaracion personal) | {{OK}} | `gbm_blocks.verify_document()` |
| Fuentes con fecha y accesion | {{OK}} | pagina 9 |
| Sin contenido de terceros (cifras, texto, marca, contactos) | {{OK}} | revision |
| Fechas de cronologia y estimaciones `e` identificadas | {{OK}} | revision |

## Limites

- {{LIMITE 1: p. ej. consenso de una sola fuente; probabilidades de juicio propio, no calibradas}}
- {{LIMITE 2: campos sin dato y por que}}
- {{LIMITE 3: sin captura de cartera / posicion}}
- No es asesoramiento financiero; la decision es del usuario.

## Como regenerar

```
cd {{RAIZ_SINGULAR_O_CARPETA_EMPRESA}}
python -I motor/collect_template.py {{TICKER}} {{CIK10}} {{PAR1:CIK}} {{PAR2:CIK}} --out data
python -I motor/insiders_template.py {{TICKER}} {{CIK_SIN_CEROS}} {{DESDE_AAAA-MM-DD}} data
python -I model_{{tk}}.py
python -I build_{{tk}}.py
"C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="{{RUTA}}\render\{{TICKER}}_gbm_{{FECHA_CORTE}}.pdf" "file:///{{RUTA}}/render/{{TICKER}}_gbm_{{FECHA_CORTE}}.html"
pdfinfo render\{{TICKER}}_gbm_{{FECHA_CORTE}}.pdf
pdftoppm -r 110 -png render\{{TICKER}}_gbm_{{FECHA_CORTE}}.pdf render\pages\p
```

Fuentes locales usadas: {{LISTA de archivos en data/ y src/ con fecha de descarga}}.

## Historial de versiones

| Version | Fecha | Cambio | Autor |
|---|---|---|---|
| 1.0 | {{FECHA_CORTE}} | Primera entrega ({{MODO}}). | {{AUTOR}} |
