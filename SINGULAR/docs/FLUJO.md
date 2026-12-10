# Flujo de trabajo: ciclo de vida de un reporte

Comando conceptual: `TICKER gbm` = PDF de nueve páginas + HTML autocontenido + JSON + nota de control. `TICKER gbm datos` = solo JSON y tablas. `TICKER gbm + módulo` añade comparativa, drawdown, insiders o propiedad institucional.

## 1. Ciclo de vida

```mermaid
flowchart TD
    A[0. Contexto previo<br/>historia, posición, notas] --> B[1. Collect<br/>data/]
    B --> C[2. Transcribir resultados<br/>8-K/10-K/10-Q con aserciones]
    C --> D[3. Model<br/>model_tk.py -> tk_input.json]
    D --> E[4. Build<br/>build_tk.py, 73 bloques]
    E --> F[5. PDF Chrome headless]
    F --> G[6. Verificación<br/>aritmética, matriz, 9 páginas a vista]
    G -->|falla| E
    G --> H[7. Entrega<br/>PDF+HTML+JSON+nota de control]
    H --> I[8. Seguimiento<br/>evento -> modo actualizar]
    I --> C
```

| Paso | Qué se hace | Criterio de salida |
|---|---|---|
| 0 | Revisar qué se sabe del ticker (notas previas, tesis, si hay posición). Sin registros: decirlo. Sin posición: decirlo; no crear pesos ficticios | Modo elegido: comprar / mantener / actualizar |
| 1 | `python motor/collect_template.py TICKER CIK10 PAR:CIK --out reportes/<empresa>_<fecha>/data` y `python motor/insiders_template.py TICKER CIK DESDE reportes/<empresa>_<fecha>/data` | `data/` con chart, facts, submissions, consenso, insiders |
| 2 | Leer 10-K/10-Q/8-K más recientes; transcribir cifras con aserciones. Si el 10-Q es anterior al último reporte, usar el 8-K para lo nuevo | Cifras con documento, periodo, fecha de presentación y sección |
| 3 | Escribir `model_<tk>.py` con `gbm_model` (`tech_block`, `returns`, `beta_corr`, `pe_series`, `scen`, `expected`, `entry_zone`, `conviction_score`, `insiders_summary`) y guardar `data/<tk>_input.json` | Aserciones pasan; probabilidades suman 100 |
| 4 | Copiar `motor/build_template.py` a `build_<tk>.py`, cargar el JSON en lugar de `EJEMPLO`, sustituir cada `TODO`. **No borrar bloques**: `G.na(titulo, motivo)` | `assemble()` no lanza `ValueError` |
| 5 | Chrome headless: `--headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf` | PDF de 9 páginas carta |
| 6 | `pdftoppm -r 110`; revisar **cada** página contra la matriz; ninguna con texto bajo el pie; ≥ ~85 % de uso; `matriz_control()` | Lista de control del estándar completa |
| 7 | Guardar PDF, HTML, JSON y nota de control (con la matriz ✓ / n/a) en `reportes/` | Los cuatro coinciden tras la última edición |
| 8 | Ante un evento, modo actualizar (sección 3) | Nueva versión registrada |

Regla de oro: **el esqueleto es único**. No se parte del reporte de otra empresa con estructura distinta.

## 2. Modos

La estructura (73 bloques) es idéntica en todos los modos; **cambia el contenido de la página 8** y el titular de la página 1.

| | Comprar (sin posición) | Mantener (posición existente) | Actualizar (tras un evento) |
|---|---|---|---|
| Disparador | Se evalúa una empresa nueva | Se revisa una posición vigente | Resultados, 10-Q, 8-K relevante, fallo, cambio de dirección |
| Titular pág. 1 | ESPERAR o COMPRAR con zona | MANTENER con umbrales | Veredicto vigente tras el evento |
| `mapa_entrada` / `grafica_zonas` | Zonas **nuevas** A/B/C con retorno por zona | Zonas del **plan vigente**, citadas sin modificar | Zonas **vigentes tras el evento** |
| `posicion_maxima` | Máximo y tramos propuestos (hipotéticos, no ejecutados) | Peso actual frente a umbrales; qué haría subir o bajar el peso | Se revisa si cambió |
| `encaje_cartera` | Peso resultante, regla de siete, efectivo | Peso actual | Peso antes → ahora |
| `historia_vboveda` | Sin registros: se dice | Historia y tesis de la posición | Versión previa y qué cambió |
| Sección extra | — | — | «Actualización»: qué cambió, historial de versiones, veredicto |

En cualquier modo el mapa de precios y la posición máxima aparecen al menos como resumen; si no hay decisión de compra se explica por qué. Si no hay zonas calculables: tabla y gráfica con `n/a: motivo` (la gráfica nunca se omite, estándar v2.3).

## 3. Actualizar un reporte tras un evento

Ejemplo real: actualización tras el 10-Q de un trimestre ya adelantado por un 8-K de resultados.

1. **Conservar la versión previa.** Copiar `build_<tk>.py` y `model_<tk>.py` a `*_before_<evento>.py` (p. ej. `build_nvda_before_10q.py`). No se borra una versión sin registrar sus cifras.
2. **Obtener el documento nuevo** (10-Q, 8-K) y convertirlo a texto para leerlo y citar sección.
3. **Aplicar parches con aserciones.** Un script `apply_<evento>.py` con una función `patch(archivo, [(antes, después), ...])` que hace `assert s.count(antes) >= 1` antes de reemplazar: si el texto previo no existe, el parche falla en vez de pasar en silencio.
4. **Qué suele cambiar:**
   - Cifras que pasan de «preliminar/8-K» a «presentado/10-Q»; avisos tipo «el 10-Q aún no se presentó» desaparecen.
   - Cortes de precio y de series (precio intradía → cierre; fecha de corte técnica).
   - Portada (resumen de resultados), geografía/segmentos, último trimestre, deuda y balance.
   - Escenarios, PO y zonas **solo si** el juicio cambia, y entonces se registra «antes → ahora».
   - Hechos nuevos del evento (por ejemplo un 8-K de cambios de dirección) entran en riesgos, salida y sesgos.
5. **Regenerar** (build → PDF) y repetir la verificación completa de nueve páginas, no solo de las páginas tocadas.
6. **Registrar** en la nota de control: versión, fecha, evento, qué cambió, veredicto vigente y la matriz de bloques.

## 4. Versionado y nota de control

- Carpeta por reporte: `reportes/<empresa>_<AAAA-MM-DD>/` con `data/`, `render/` (HTML, PDF, `pages/`), scripts de build y modelo.
- Una actualización sobre el mismo evento conserva la fecha del reporte y añade sufijo de versión en la nota de control; un reporte nuevo en otra fecha crea carpeta nueva.
- Fechas en datos y nombres: `AAAA-MM-DD`; visibles en el reporte: `Mes DD, AAAA`.
- La **nota de control** contiene: fecha de corte, modo, versión, fuentes (documento, periodo, fecha de presentación, accesión), la tabla `matriz_control()` con ✓ / n/a por bloque, aserciones ejecutadas, divergencias entre fuentes, supuestos propios, campos **sin dato** y limitaciones.
- Lista de control de entrega (estándar): 9 páginas exactas en orden; matriz completa; construido desde el esqueleto; cifras con fuente/fecha o marcadas `e`/consenso/sin dato; aritmética validada; fechas y cronología correctas; sin texto copiado de la referencia; PDF, HTML, JSON y nota coinciden.

## 5. Rutinas de seguimiento (método de análisis)

- A las 24 h de resultados: actualizar ficha, guía, ingresos, causas y estado de la tesis.
- Semanal: revisar calendario, alertas y zonas.
- Mensual: pesos, límites y sesgos.
- Trimestral: comparar decisiones con resultados sin justificar errores a posteriori.

Ver [METODO_ANALISIS.md](METODO_ANALISIS.md) para el contenido analítico y [ARQUITECTURA.md](ARQUITECTURA.md) para el motor.
