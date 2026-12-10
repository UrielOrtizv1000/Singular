# Galería de gráficas (motor/gbm_lib.py)

Todos los ejemplos usan datos FICTICIOS ("EJEMPLO"). Regenerar: `python -I galeria.py` (ver README.md). Vista completa: `galeria.html`; SVG sueltos en `svg/`, PNG en `png/`.

Convenciones comunes
- `import gbm_lib as G` (con `sys.path` a `motor/`). Todas devuelven un string `<svg ... class="svg">`; el CSS (`G.make_css()`) pone `.svg{width:100%;height:auto}`.
- **Media columna** (dona, hbars, zonas, escenarios, matriz, recomendaciones, spark_bars, combo_fcf, stacked_cum, rev_oi): envolver en `<div style="width:250pt">…</div>` (en build_template es `HALF()`), o ocupan todo el ancho y rompen la página. **Ancho completo**: price_chart, rsi_chart, multi_line (sin envolver).
- Unidades de dinero de combo_fcf / rev_oi_chart / stacked_cum: **US$ millones** (se muestran en miles de millones con `/1000`).
- `G.init(meta, tech, items, price)` es obligatorio antes de `scen_bars()` y `rsi_chart()` (usan globals `items`, `P`, `TECH`), y de `G.page()`.
- Paleta: `G.TEAL, BLUE, TURQ, CORAL, RED, NAVY, SAGE, LAV, GREY, PALE`.

---
## donut — `donut(segs, centre, sub, w=270, h=118, colors=None)`
Mezcla de ventas/ingresos. Cuándo: composición de 2–5 partes (>5 reutiliza colores). `segs=[(nombre, valor)]` (cualquier unidad; se muestra % y valor), `centre` texto grande (p. ej. total), `sub` texto pequeño debajo.
```python
G.donut([('Segmento A',600),('Segmento B',300),('Segmento C',100)], '1,000', 'mezcla de ventas')
```
Aparece: p1 `dona_mezcla`. Error común: sin envolver en 250pt. Etiquetas largas se salen (el espacio de texto es ~130 unidades). PNG: `png/donut.png`

## hbars — `hbars(rows, w=270, h=70, unit='%', color=BLUE, maxv=None, label_w=112, dec=0)`
Barras horizontales (crecimiento por segmento, "dónde crece"). `rows=[(nombre, valor>=0)]`. Los valores negativos NO se soportan (ancho negativo): úsalo con valores ≥ 0 o pasa el signo en el nombre. `h` NO se calcula: ~ `6+14*n` (n filas) o las barras se cortan; en build_template `h=62` para 3-4 filas. `dec`=decimales de la etiqueta.
```python
G.hbars([('Segmento A',12.0),('Segmento B',5.0)], h=40, unit='%', dec=1, label_w=118)
```
Aparece: p1 `barras_crecimiento`, p2 `donde_crece`. PNG: `png/hbars.png`

## combo_fcf — `combo_fcf(cats, rev, fcf, capex_ratio, w=270, h=150)`
Barras de ventas + línea de flujo libre; cajas grises arriba con CAPEX/ventas (%). `cats` etiquetas (años), `rev` y `fcf` en US$ m, `capex_ratio` en % (float). Listas de igual largo.
```python
G.combo_fcf(['2024','2025','2026E'], [200000,240000,280000], [100000,130000,160000], [6.0,7.1,8.3])
```
Aparece: p2 `flujo_libre_grafica`. **Error común / quirk:** la etiqueta del FCF cambia de color con un umbral fijo de 60,000 (US$ m): si fcf < 60000 la etiqueta es teal y se dibuja sobre la barra azul (casi ilegible, ver cualquier serie pequeña). Para empresas chicas, reescala las cifras o acepta que las etiquetas bajas se vean mal. PNG: `png/combo_fcf.png`

## stacked_cum — `stacked_cum(labels, vals, cap, w=270, h=150)`
FCF acumulado como % de la capitalización: cada barra apila el aporte del año. `vals` = FCF por periodo (US$ m), `cap` = capitalización (US$ m). Eje Y fijo en **0–14 %** (hardcoded): si el acumulado supera 14% se sale del marco (la leyenda dice "fuera de escala"). Máx. 6 colores.
```python
G.stacked_cum(['A1','A2','A3'], [900,1000,1100], 100000)
```
Aparece: p2 `fcf_acumulado`. PNG: `png/stacked_cum.png`

## multi_line — `multi_line(xs, series, ymax, w=340, h=150, ytick=20, hline=None, note=None, hline_label='Mediana')`
Líneas de múltiplos (P/U) en el tiempo. `xs` etiquetas, `series=[(nombre, valores|None, color, grosor)]`, `ymax` tope en "x", `ytick` paso de rejilla, `hline` valor de la mediana. **Recorta**: valores `None` o `> ymax` se tratan como hueco y cortan la línea (y no se dibuja el punto). Elige `ymax` para que quepa la mayoría; el parámetro `note` no se usa. Mínimo 2 puntos en `xs` (con 1 → ZeroDivisionError).
```python
G.multi_line(['2024','2025','2026'], [('EMPRESA',[18,22,27],G.BLUE,1.6)], ymax=40, ytick=10, hline=22.5, hline_label='Mediana EMPRESA')
```
Aparece: p3 `pu_historico` (empresa y pares en las MISMAS fechas). Ancho completo. PNG: `png/multi_line.png`

## price_chart — `price_chart(dates, price, lines=(), w=540, h=150, ymin=None, ymax=None, marks=(), bands=None, yfmt='{:.0f}')`
Precio con líneas horizontales, bandas/medias y marcas de evento. `dates` strings ISO `AAAA-MM-DD` (el eje muestra `dates[i][2:7]` = `AA-MM`), `price` lista de igual largo, `lines=[(nombre, valor, color)]` (consenso, PO…), `bands=[(nombre, serie|None, color)]` (SMA; `None` al inicio permitido), `marks=[(fecha, etiqueta, color)]` **tupla de 3, la fecha debe existir EXACTA en `dates`** (si no, se omite en silencio); las etiquetas alternan desfase vertical (-6,+10,-16,+20) por orden.
```python
G.price_chart(dates, px, lines=[('Consenso',118,G.TEAL),('Mi PO',110,G.CORAL)], ymin=80, ymax=130,
              bands=[('SMA10', sma, G.NAVY)], marks=[(dates[12],'Resultados',G.CORAL)])
```
Aparece: p5 `grafica_precio_ancho` (≥540×150), p8 `tecnico`. Errores: (1) **`lines` vacío + `ymax=None` lanza TypeError** (bug, ver abajo): pasa siempre `ymax` o al menos una línea. (2) las líneas fuera de [ymin,ymax] se salen del marco. (3) las bandas no tienen etiqueta visible (el nombre no se dibuja). PNG: `png/price_chart.png`

## rsi_chart — `rsi_chart(dates, vals, w=540, h=62)`
RSI14 con guías 30/50/70. Requiere `G.init(tech={'as_of': 'AAAA-MM-DD', 'rsi14': valor})`: el texto "RSI14 Wilder al …" lee `TECH`. `vals` 0–100. `dates` no se usa realmente (solo `vals`). Aparece: p8 `tecnico`, bajo el price_chart. PNG: `png/rsi_chart.png`

## scen_bars — `scen_bars(w=270, h=130)`
Tres barras Bajista/Base/Alcista (precio, prob, retorno, UPA × múltiplo) y línea punteada del precio de hoy. **No recibe argumentos de datos:** usa globals `G.items` y `G.P` fijados con `G.init(items=..., price=...)`. Cada item: `name` ∈ {'Bajista','Base','Alcista'} (exactamente, en ese orden), `prob` (%), `price`, `ret_pct` (%), `eps`, `multiple`. Exactamente 3 items. Sin init → ValueError. Si hoy ≈ precio de una barra, la etiqueta queda cruzada por la línea punteada (cosmético).
```python
G.init(meta, tech, items=scenarios, price=100.0); G.scen_bars()
```
Aparece: p7 `escenarios_grafica` (media columna). PNG: `png/scen_bars.png`

## risk_matrix — `risk_matrix(risks, w=250, h=150)`
Matriz 5×5 probabilidad × impacto con burbujas numeradas. `risks=[{'p':1..5,'i':1..5, ...}]` enteros (el color usa `p*i//7`: ≥21 rojo). Nombres no se dibujan: la lista numerada va en la tabla `mapa_riesgos`, en el mismo orden. Aparece: p7 `matriz_pxi`. Error: dos riesgos con igual (p,i) se superponen. PNG: `png/risk_matrix.png`

## spark_bars — `spark_bars(vals, labels, color=BLUE, w=270, h=100, dec=1, div=1000, unit='')`
Barras simples (ventas/UPA/margen por trimestre). `div` divide el valor para la etiqueta (US$ m → mil M con 1000), `unit` sufijo (`' mil M'`, `'%'` con `div=1`). Solo valores ≥ 0. Aparece: p6 `graficas_trimestrales` (una por métrica). PNG: `png/spark_bars.png`

## rev_oi_chart — `rev_oi_chart(cats, rev, oi, om, w=270, h=150)`
Barras dobles ventas (azul) y utilidad operativa (turquesa) con recuadro del margen operativo `om` (%). `rev`, `oi` en US$ m. Misma disposición que combo_fcf. Aparece: módulo opcional v2.2 (p2/p6 según empresa; no está en MATRIX). PNG: `png/rev_oi_chart.png`

## ratings_svg — `ratings_svg(r, w=250, h=96)`
Barras horizontales de recomendaciones. `r=dict(strong_buy, buy, hold, sell, strong_sell)` enteros (nº de analistas). Aparece: p5 `recomendaciones`. Media columna. PNG: `png/ratings_svg.png`

---
## zone_chart — LA GRÁFICA DE ZONAS DE ENTRADA (estándar en todos los reportes)
`zone_chart(zones, scen_lines, w=270, h=150, lo=None, hi=None)`
- `zones=[('A', precio, color), ('B', …), ('C', …)]` : cada tramo dibuja una **franja sombreada (10% opacidad) desde el piso del gráfico hasta su precio**, una línea punteada y la etiqueta **`Tramo X · US$precio`** (izquierda). Como el sombreado es acumulativo hacia abajo, la parte más oscura (abajo) es el tramo C, la zona de mayor margen de seguridad. Precios en US$, enteros visualmente (`{v:,.0f}`).
- `scen_lines=[(nombre, precio, color, dy)]`: líneas continuas de referencia a todo el ancho con etiqueta a la derecha `Nombre US$precio`. Estándar: **Hoy** (RED), **PO base** (BLUE), **Bajista** (CORAL) y **Alcista** (TEAL). `dy` es el desfase vertical de la etiqueta en unidades SVG (negativo = arriba de la línea; `-3` normal; usa `+8` o `-9` para separar dos líneas con precios muy cercanos, p. ej. Hoy ≈ Tramo A).
- Ejemplo (png/zone_chart.png):
```python
zones = [('A',99,G.BLUE),('B',92,G.SAGE),('C',85,G.TURQ)]
G.zone_chart(zones, [('Hoy',100,G.RED,-3),('PO base',110,G.BLUE,-3),('Bajista',70,G.CORAL,-3),('Alcista',140,G.TEAL,-3)], lo=60, hi=150)
```
- **Elegir `lo` / `hi`:** por defecto `lo = 0.85 × min(todos los precios)` y `hi = 1.06 × max`. Fija `lo` ≈ 5–10% por debajo de la línea más baja (normalmente Bajista) y `hi` ≈ 5–8% por encima de la más alta (Alcista) para dejar aire a las etiquetas. Evita rangos enormes: el paso de la rejilla se calcula `max(10, (hi-lo)/6 redondeado a decenas)`, así que en acciones de < US$50 la rejilla queda con pocas líneas (aún funciona; solo es de pasos enteros de 10).
- **Derivar los precios de tramo:** parte de los MISMOS escenarios del reporte. Calcula el valor esperado ponderado `EV = Σ prob_i × price_i / 100` (25%×70 + 50%×110 + 25%×140 = 107.5) y define cada tramo como el precio al que el retorno esperado sería +9% / +17% / +27%:
```python
EV = sum(s['prob']*s['price'] for s in items)/100
zones = [(n, round(EV/(1+r)), c) for n,r,c in (('A',.09,G.BLUE),('B',.17,G.SAGE),('C',.27,G.TURQ))]   # 99, 92, 85
```
  A = entrada inicial (retorno aceptable), B = entrada con margen, C = entrada oportunista. Los mismos precios deben aparecer en la tabla `mapa_entrada` (mismo orden y retorno base `PO/p − 1`) y en la posición máxima por tramos (p8). Si Hoy ya está por debajo de A, el tramo A queda "activo"; si Hoy > A, el reporte debe decir ESPERAR.
- Aparece: p8 `grafica_zonas` (junto a `mapa_entrada`). Media columna: envolver en 250pt. Errores comunes: tramos no ordenados A>B>C; etiquetas Hoy/Tramo A superpuestas (usa `dy`); olvidar `lo` y que Bajista quede pegada al borde.

---
## Componentes (HTML/CSS de `make_css()`)
| Componente | Uso | PNG |
|---|---|---|
| `tbl(head, rows, cls='', hl_row=None)` | Tabla; `cls='sens'` centra celdas y sombrea la 1ª columna (sensibilidad UPA × múltiplo). Celda destacada: `<span class="hl">US$110</span>` (fondo turquesa, texto blanco). | `png/tbl_sens.png` |
| `tbl(..., hl_row=i)` | Marca la fila i con `class="hlrow"`. **make_css() NO define `.hlrow`**: sin CSS adicional no se resalta. Solución: añadir `tr.hlrow td{background:#D5EFEB;font-weight:700}` a la hoja, o usar `span.hl` en las celdas. La galería inyecta ese CSS extra. | `png/tbl_hlrow.png` |
| `div.kpis` | Franja de KPIs de portada (`<span><b>PO 12m:</b> …</span>` ×4). | `png/kpis.png` |
| `div.callout` (o `.tag`) | Caja gris con borde izquierdo teal (PO, avisos). | `png/callout.png` |
| `div.verdict` | Caja teal de acción/decisión (texto blanco). Páginas 1 y 8. | `png/verdict.png` |
| `div.contact` | Banda gris de 3 columnas (`<div>` hijos) con marca/alcance/fecha. p5 `banda_marca`. | `png/contact.png` |
| `div.panel` | Panel gris redondeado con `h2.teal` y `ol`. | `png/panel.png` |
Otros: `G.na(titulo, motivo)` (bloque no aplicable), `G.ul(lista)`, `G.usd/pc/n0`.

---
## Problemas hallados al usar los helpers aislados (motor/ NO modificado)
1. `price_chart(dates, price)` sin `lines` y sin `ymax` → `TypeError: Value after * must be an iterable` (precedencia de `*(...) if lines else 0`). Alternativa: pasar `ymax` explícito (o `lines`).
2. `scen_bars()` / `rsi_chart()` dependen de globals: sin `G.init(items=..., price=..., tech=...)` fallan (`ValueError: max() ... empty`) o muestran valores vacíos.
3. `multi_line` con 1 solo punto → ZeroDivisionError; parámetro `note` ignorado.
4. `combo_fcf`: umbral 60,000 fijo para color/posición de la etiqueta FCF (legibilidad pobre en empresas pequeñas).
5. `stacked_cum`: eje Y fijo 0–14%.
6. `tbl(hl_row=...)` genera `class="hlrow"` sin regla CSS.
7. `hbars`: no admite negativos; `h` manual.
8. SVG sin `xmlns` ni `font-family` propios (heredan del CSS de la página); para abrirlos solos, `galeria.py` los envuelve con xmlns, width/height, `<style>` con la fuente Plex (base64) y fondo blanco.
