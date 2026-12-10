# -*- coding: utf-8 -*-
"""build_template — esqueleto de `TICKER gbm` v2.3 (9 paginas, 73 bloques obligatorios). EJEMPLO ejecutable con datos FICTICIOS.
Como usarlo para una empresa real:
  1) Copia esta carpeta de trabajo: <empresa>_<fecha>/ ; ejecuta collect_template.py e insiders_template.py (datos reales en data/).
  2) Escribe model_<tk>.py con gbm_model (tech_block, returns, beta_corr, pe_series, scen, entry_zone, conviction_score) y guarda data/<tk>_input.json con el MISMO esquema que EJEMPLO (abajo).
  3) En este archivo sustituye EJEMPLO por la carga de ese JSON y reemplaza cada TODO por texto de la empresa. No borres bloques: si no aplica, usa G.na(titulo, motivo).
  4) python build_<tk>.py ; Chrome headless --print-to-pdf ; pdftoppm ; revisar las 9 paginas contra la matriz ; copiar a la boveda + nota de control con matriz_control().
Para ver las referencias completas (texto real de cada bloque) lee ../aapl_2026-12-09/build_aapl.py (modo comprar) y ../nvda_2026-12-09/build_nvda.py (modo actualizar); ../meli_2026-12-09/build_meli.py (fintech/credito)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gbm_lib as G, gbm_blocks as B
from gbm_lib import usd, pc, tbl, ul, n0, hbars, donut, spark_bars, price_chart, scen_bars, risk_matrix, multi_line, rsi_chart, ratings_svg, zone_chart, rev_oi_chart, na

# ----------------------------------------------------------------- esquema de datos (FICTICIO): sustituir por <tk>_input.json
EJEMPLO = dict(
    meta=dict(ticker='EJEMPLO', company='Empresa Ejemplo, S.A.', report_display='Diciembre 09, 2026', cutoff='2026-12-09'),
    price=100.0, shares_m=1000.0, po=110.0, po_eps=5.5, po_mult=20,
    segments=[('Segmento A', 600), ('Segmento B', 300), ('Segmento C', 100)], growth=[('Segmento A', 12.0), ('Segmento B', 5.0), ('Segmento C', -2.0)],
    scenarios=[dict(name='Bajista', prob=25, price=70, ret_pct=-30.0, eps=4.0, multiple=17.5, rev=1000, om_pct=18, assumption='ficticio'),
               dict(name='Base', prob=50, price=110, ret_pct=10.0, eps=5.5, multiple=20, rev=1100, om_pct=20, assumption='ficticio'),
               dict(name='Alcista', prob=25, price=140, ret_pct=40.0, eps=6.5, multiple=21.5, rev=1200, om_pct=22, assumption='ficticio')],
    ratings=dict(strong_buy=5, buy=5, hold=8, sell=1, strong_sell=1), zones=[('A', 90, G.BLUE), ('B', 80, G.SAGE), ('C', 70, G.TURQ)],
    score=[('ROIC > 15%', 'ficticio', 20, 20), ('FCF positivo y creciente', 'ficticio', 20, 20), ('Deuda/EBITDA < 2x', 'ficticio', 0, 20), ('Ingresos > 15% anual', 'ficticio', 0, 20), ('PEG < 1.5', 'ficticio', 0, 10), ('Upside a consenso > 25%', 'ficticio', 0, 10)])
D = EJEMPLO; MARCA = 'EJEMPLO — datos ficticios, no usar para decidir. '

def HALF(svg):
    """Los SVG de media columna (dona, zonas, escenarios, matriz, recomendaciones) miden 100% del ancho: envolverlos en una columna de ~250 pt o se comen la pagina. Las de pagina completa (precio, FCF) no."""
    return f'<div style="width:250pt">{svg}</div>'

def scenarios_expected(items): return sum(s['prob'] * s['price'] for s in items) / 100

def p1(D):
    P, items = D['price'], D['scenarios']; ep = scenarios_expected(items); pot = (D['po'] / P - 1) * 100
    return {'kpis': f'<div class="kpis"><span><b>PO 12m:</b> {usd(D["po"])}</span><span><b>Potencial:</b> {pc(pot, 1, True)}</span><span><b>Capitalización:</b> US${P*D["shares_m"]/1000:.1f} mil M</span><span><b>Precio:</b> {usd(P, 2)}</span></div>',
            'titular': f'<p class="hero">{MARCA}TODO: una frase con la tesis (calidad, precio, qué rinde el caso base).</p>',
            'quien_es': '<h2>¿Quién es la empresa?</h2><p>TODO: qué vende, cómo gana dinero y un ejemplo concreto de cliente.</p>',
            'resultados': '<p>TODO: resultados del último periodo (fuente: 8-K/10-K con fecha).</p>',
            'dona_mezcla': HALF(donut(D['segments'], '1,000', 'mezcla de ventas')) + '<p class="note">TODO: fuente y fecha; suma = 100%.</p>',
            'barras_crecimiento': '<h2>Crecimiento por segmento (%)</h2>' + hbars(D['growth'], h=62, unit='%', dec=1, label_w=118),
            'tesis': '<h2 class="teal">Tesis de inversión</h2><ol><li>TODO tesis 1</li><li>TODO tesis 2</li><li>TODO tesis 3</li></ol>',
            'valuacion': f'<h2 class="teal">Valuación</h2><p>PO = UPA {D["po_eps"]:.2f} × {D["po_mult"]}x = <b>{usd(D["po"])}</b>. Retorno esperado ponderado {pc((ep/P-1)*100, 1, True)} (probabilidades de juicio propio, no calibradas).</p>',
            'riesgos': '<h2 class="teal">Cinco riesgos</h2>' + ul(['TODO riesgo 1', 'TODO riesgo 2', 'TODO riesgo 3', 'TODO riesgo 4', 'TODO riesgo 5']),
            'accion_sugerida': '<div class="verdict"><b>Acción sugerida: TODO (ESPERAR / COMPRAR / MANTENER)</b>; zonas y posición máxima en la página 8.</div>',
            'salida': '<h2 class="teal">Qué rompería la tesis (salida)</h2>' + ul(['<b>Desaceleración:</b> TODO umbral', '<b>Manipulación contable futura:</b> TODO señales', '<b>Inestabilidad con la dirección:</b> TODO', '<b>Propio:</b> TODO']),
            'cronologia': '<h2 class="teal">Cronología reciente</h2>' + tbl(['Fecha', 'Hecho', 'Cierre'], [['AAAA-MM-DD', 'TODO', 'US$0.00']] * 3)}

def p2(D):
    return {'ventajas': '<h2>Ventajas competitivas</h2>' + ul(['TODO ventaja con cifra y fuente']), 'barreras': '<h2>Barreras de entrada</h2>' + ul(['TODO barrera']),
            'donde_crece': '<h2>Dónde crece</h2>' + hbars(D['growth'], h=62, unit='%', dec=1, label_w=118) + '<p class="note">Sustituto de cuota de mercado si no hay serie primaria: decirlo aquí.</p>',
            'flujo_libre_grafica': na('Evolución del flujo libre', 'TODO: barras ventas + línea FCF (G.combo_fcf) con CAPEX/ventas'), 'fcf_acumulado': na('FCF acumulado como % de la capitalización', 'TODO: G.stacked_cum'),
            'compromisos_fuera_balance': na('Compromisos y exposición fuera de balance', 'TODO: suministro, arrendamientos, garantías, deuda nueva (10-K)'),
            'calidad_utilidades': na('Indicadores de calidad de utilidades', 'TODO: margen operativo, FCF/utilidad neta, compensación en acciones/ventas')}

def p3(D):
    P = D['price']; rows = [[f'{m}x', usd(D['po_eps'] * m)] for m in (16, 18, 20, 22, 24)]
    return {'callout_po': f'<div class="callout"><b>PO 12 meses (base propio): {usd(D["po"])}.</b> UPA {D["po_eps"]:.2f} × {D["po_mult"]}x.</div>', 'que_descuenta': '<h2>¿Qué descuenta el mercado?</h2><p>TODO</p>',
            'pu_historico': na('P/U histórico', 'TODO: gbm_model.pe_series para empresa y pares en las MISMAS fechas; G.multi_line(..., hline=mediana, hline_label="Mediana EMPRESA")'),
            'comparables': na('Comparables', 'TODO'), 'sensibilidad': '<h2>Sensibilidad UPA × múltiplo</h2>' + tbl(['Múltiplo', 'UPA base'], rows, 'sens'),
            'segundo_metodo': na('Segundo método', 'TODO: FCF/valor de empresa o valor en libros'), 'valuacion_inversa': na('Valuación inversa', 'TODO: UPA requerida = precio × (1 + r) ÷ múltiplo'),
            'retorno_por_precio': '<h2>Retorno a 12 meses según el precio de entrada</h2>' + tbl(['Precio de compra', 'Retorno base'], [[usd(x), f'{(D["po"]/x-1)*100:+.0f}%'] for x in (110, 100, 90, 80, 70)])}

def p4(D):
    return {k: na(t, 'TODO') for k, t in [('ficha_accion', 'Información de la acción'), ('retornos', 'Retornos'), ('multiplos', 'Múltiplos'), ('balance', 'Balance'), ('estimados', 'Estimados y resultados'), ('puente_flujo', 'Puente de CFO a FCF'),
            ('accionistas', 'Principales accionistas (13G/13F/proxy)'), ('insiders', 'Insiders (Forms 4) — gbm_model.insiders_summary'), ('recompras_deuda', 'Recompras y deuda')]}

def p5(D):
    P = D['price']; dates = [f'2026-{m:02d}-01' for m in range(1, 13)]; px = [P * (1 + .01 * i) for i in range(12)]
    return {'consenso_texto': '<h2>Consenso del mercado</h2><p>TODO: n analistas, fuente y fecha, objetivo promedio/mediana/rango.</p>', 'recomendaciones': HALF(ratings_svg(D['ratings'])),
            'grafica_precio_ancho': '<div class="chartbox"><b>Precio y objetivos (US$) — 12 meses</b>' + price_chart(dates, px, lines=[('Consenso', P * 1.1, G.TEAL), ('Mi PO', D['po'], G.CORAL)], w=540, h=150, ymin=80, ymax=140) + '<small>Ancho completo (540 × 150 mínimo, v2.3); marcar eventos con marks=[(fecha, etiqueta, color)].</small></div>',
            'revisiones': na('Últimas revisiones de analistas', 'TODO'), 'consenso_vs_propio': na('Consenso frente a mi estimación', 'TODO'), 'reaccion_eventos': na('Reacción del precio por evento', 'TODO'),
            'banda_marca': '<div class="contact"><div><b>' + G.brand() + '</b><br>Elaborado con IA personal<br>Formato inspirado en GBM Research</div><div><b>Alcance</b><br>TODO</div><div><b>Fecha de corte</b><br>TODO</div></div>',
            'declaraciones': '<h2>Declaraciones y límites</h2><p>TODO: fuentes, límites, “no es un reporte de GBM”.</p>'}

def p6(D):
    return {k: na(t, 'TODO') for k, t in [('resumen_negocio', 'Resumen del negocio (Lynch, círculo de competencia)'), ('salud_financiera', 'Salud financiera (bandera)'), ('trimestres', 'Últimos trimestres'),
            ('ultimo_trimestre', 'Último trimestre línea por línea'), ('deuda_balance', 'Deuda y calidad del balance'), ('graficas_trimestrales', 'Gráficas trimestrales (G.spark_bars)')]}

def p7(D):
    risks = [dict(name=f'Riesgo {i}', p=3, i=3, sig='TODO') for i in range(1, 6)]
    return {'vientos': na('Vientos de cola y de frente', 'TODO'), 'catalizadores': na('Catalizadores (máx. 3)', 'TODO'), 'mapa_riesgos': tbl(['#', 'Riesgo', 'P', 'I'], [[str(i + 1), r['name'], '3', '3'] for i, r in enumerate(risks)]),
            'matriz_pxi': HALF(risk_matrix(risks)), 'alcista_bajista': na('Caso alcista vs. bajista', 'TODO'), 'premortem': na('Pre-mortem', 'TODO'),
            'escenarios_tabla': '<h2>Escenarios a 12 meses</h2>' + tbl(['Caso', 'Prob.', 'UPA', 'P/U', 'Precio', 'Retorno'], [[s['name'], f"{s['prob']}%", f"{s['eps']:.2f}", f"{s['multiple']}x", usd(s['price']), f"{s['ret_pct']:+.1f}%"] for s in D['scenarios']]),
            'escenarios_grafica': HALF(scen_bars())}

def p8(D):
    z = [[f'Tramo {n}', usd(p), f'{(D["po"]/p-1)*100:+.0f}%'] for n, p, _ in D['zones']]
    return {'historia_vboveda': na('Historia en Vboveda', 'TODO: notas existentes; sin posición = decirlo'), 'filtro': na('Filtro inicial', 'TODO'),
            'conviction_score': '<h2>Conviction Score</h2>' + tbl(['Criterio', 'Evidencia', 'Puntos'], [[a, b, f'{c}/{d}'] for a, b, c, d in D['score']]) + f"<p><b>Total {sum(x[2] for x in D['score'])}/100.</b> No es probabilidad.</p>",
            'tecnico': na('Técnico', 'TODO: gbm_model.tech_block + price_chart con SMA'), 'encaje_cartera': na('Encaje en la cartera (regla de siete)', 'TODO'),
            'mapa_entrada': '<h2>Mapa de precios de entrada</h2>' + tbl(['Zona', 'Precio', 'Retorno base'], z), 'grafica_zonas': HALF(zone_chart(D['zones'], [('Hoy', D['price'], G.RED, -3), ('PO base', D['po'], G.BLUE, -3)])),
            'posicion_maxima': na('Posición máxima y tramos', 'TODO: % de la cuenta y dólares; no ejecutado'), 'salida_total_parcial': na('Salida', 'TODO total y parcial'), 'sesgos': na('Sesgos y confianza', 'TODO'),
            'decision': '<div class="verdict"><b>Decisión: TODO.</b> Ningún movimiento ejecutado.</div>'}

def p9(D):
    return {'metodologia': na('Metodología aplicada', 'TODO'), 'fuentes': na('Fuentes y fecha de corte', 'TODO: tabla fuente/fecha/uso/accesión'), 'divergencias': na('Divergencias y limitaciones', 'TODO'),
            'declaraciones_finales': '<div class="callout"><b>' + G.brand() + '</b> — Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.<br>Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía. <b>No soy asesor financiero; la decisión es tuya.</b></div>'}

def main(out_html=Path('render/EJEMPLO_gbm.html')):
    G.init(meta=D['meta'], tech={'as_of': D['meta']['cutoff'], 'rsi14': 50}, items=D['scenarios'], price=D['price'])
    blocks = {1: p1(D), 2: p2(D), 3: p3(D), 4: p4(D), 5: p5(D), 6: p6(D), 7: p7(D), 8: p8(D), 9: p9(D)}
    pages = B.assemble(blocks); doc = f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{D["meta"]["company"]} — Reporte tipo GBM</title><style>{G.make_css()}</style></head><body>' + ''.join(pages) + '</body></html>'
    B.verify_document(doc); out_html.parent.mkdir(exist_ok=True); out_html.write_text(doc, encoding='utf-8')
    print(out_html, len(doc), 'paginas', len(pages)); print(B.matriz_control(blocks).count('| ✓'), 'bloques con contenido;', B.matriz_control(blocks).count('| n/a'), 'n/a;', B.matriz_control(blocks).count('FALTA'), 'faltan')
if __name__ == '__main__': main()
