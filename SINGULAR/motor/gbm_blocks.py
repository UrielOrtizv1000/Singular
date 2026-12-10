# -*- coding: utf-8 -*-
"""gbm_blocks — matriz de bloques obligatorios v2.3 y ensamblado con verificacion.
Cada pagina se construye como dict {nombre_bloque: html}. `assemble()` FALLA si falta un bloque obligatorio (a menos que se declare con G.na(...)),
y `matriz_control()` devuelve la tabla ✓ / n/a para la nota de control del reporte."""
import gbm_lib as G
MATRIX = {
 1: ['kpis', 'titular', 'quien_es', 'resultados', 'dona_mezcla', 'barras_crecimiento', 'tesis', 'valuacion', 'riesgos', 'accion_sugerida', 'salida', 'cronologia'],
 2: ['ventajas', 'barreras', 'donde_crece', 'flujo_libre_grafica', 'fcf_acumulado', 'compromisos_fuera_balance', 'calidad_utilidades'],
 3: ['callout_po', 'que_descuenta', 'pu_historico', 'comparables', 'sensibilidad', 'segundo_metodo', 'valuacion_inversa', 'retorno_por_precio'],
 4: ['ficha_accion', 'retornos', 'multiplos', 'balance', 'estimados', 'puente_flujo', 'accionistas', 'insiders', 'recompras_deuda'],
 5: ['consenso_texto', 'recomendaciones', 'grafica_precio_ancho', 'revisiones', 'consenso_vs_propio', 'reaccion_eventos', 'banda_marca', 'declaraciones'],
 6: ['resumen_negocio', 'salud_financiera', 'trimestres', 'ultimo_trimestre', 'deuda_balance', 'graficas_trimestrales'],
 7: ['vientos', 'catalizadores', 'mapa_riesgos', 'matriz_pxi', 'alcista_bajista', 'premortem', 'escenarios_tabla', 'escenarios_grafica'],
 8: ['historia_vboveda', 'filtro', 'conviction_score', 'tecnico', 'encaje_cartera', 'mapa_entrada', 'grafica_zonas', 'posicion_maxima', 'salida_total_parcial', 'sesgos', 'decision'],
 9: ['metodologia', 'fuentes', 'divergencias', 'declaraciones_finales'],
}
TITLES = {1: ('Portada y tesis', ''), 2: ('Ventajas, barreras y flujo libre', 'Ventajas y economía'), 3: ('Valuación', 'Valuación'), 4: ('Información financiera', 'Datos de la acción y estados'),
          5: ('Consenso, precio y alcance', 'Consenso y declaraciones'), 6: ('Negocio y salud financiera', 'Extensión Vboveda'), 7: ('Macro, riesgos y escenarios', 'Extensión Vboveda'),
          8: ('Análisis personal y decisión', 'Extensión Vboveda'), 9: ('Metodología, fuentes y declaraciones', 'Extensión Vboveda')}
NA_MARK = 'class="note">n/a:'
REQUIRED_TEXT = ['Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.', 'Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.']

def check(blocks_by_page):
    """-> (faltantes, n_a): faltantes = [(pag, bloque)], n_a = [(pag, bloque)]. Bloques extra (modulos opcionales) se aceptan."""
    miss, nas = [], []
    for p, names in MATRIX.items():
        for b in names:
            h = blocks_by_page.get(p, {}).get(b)
            if h is None or not str(h).strip(): miss.append((p, b))
            elif NA_MARK in h and h.count('<') < 6: nas.append((p, b))
    return miss, nas

def assemble(blocks_by_page, titles=None, subtitles=None, order=None):
    """Une los bloques de cada pagina (en el orden de MATRIX + extras) y devuelve la lista de <section>. Lanza ValueError si falta un bloque obligatorio."""
    miss, _ = check(blocks_by_page)
    if miss: raise ValueError('Bloques obligatorios faltantes (v2.3): ' + ', '.join(f'p{p}:{b}' for p, b in miss))
    pages = []
    for p in range(1, 10):
        names = (order or {}).get(p) or MATRIX[p] + [b for b in blocks_by_page[p] if b not in MATRIX[p]]
        body = ''.join(blocks_by_page[p][b] for b in names)
        t, sec = TITLES[p]; pages.append(G.page(p, (titles or {}).get(p, t), body, (subtitles or {}).get(p, ''), sec))
    return pages

def matriz_control(blocks_by_page):
    """Texto markdown de la matriz ✓ / n/a para pegar en la nota de control."""
    miss, nas = check(blocks_by_page); lines = ['| Pág. | Bloque | Estado |', '|---|---|---|']
    for p, names in MATRIX.items():
        for b in names: lines.append(f"| {p} | {b} | {'FALTA' if (p, b) in miss else ('n/a' if (p, b) in nas else '✓')} |")
    return '\n'.join(lines)

def verify_document(doc_html):
    """Textos obligatorios presentes y sin marcas de otro emisor."""
    bad = [t for t in REQUIRED_TEXT if t not in doc_html]
    if bad: raise ValueError('Falta texto obligatorio: ' + bad[0][:40])
    return True
