# -*- coding: utf-8 -*-
"""Verifica que el HTML del reporte AAPL cumpla la matriz de bloques obligatorios (gbm_v22/gbm_blocks.MATRIX, plantilla v2.3).
Cada bloque se marca en build_aapl.py con un comentario <!--b:nombre-->; el segmento llega hasta la marca siguiente (misma pagina).
Uso: python -I verificar_matriz.py   (lee render/AAPL_gbm_2026-12-09.html; imprime faltantes, n/a y la tabla de la matriz)."""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'gbm_v22'))
import gbm_blocks as GB

def blocks_from_bodies(bodies):
    """bodies = {pagina: html del cuerpo} -> {pagina: {bloque: html}}"""
    out = {}
    for p, body in bodies.items():
        parts = re.split(r'<!--b:([a-z_0-9]+)-->', body); d = {}
        for i in range(1, len(parts), 2): d[parts[i]] = d.get(parts[i], '') + parts[i + 1]
        out[p] = d
    return out

def blocks_from_html(doc):
    bodies = {}
    for m in re.finditer(r'<section class="page p(\d)">(.*?)</section>', doc, re.S): bodies[int(m.group(1))] = m.group(2)
    return blocks_from_bodies(bodies)

def main():
    doc = (HERE / 'render' / 'AAPL_gbm_2026-12-09.html').read_text(encoding='utf-8'); blocks = blocks_from_html(doc)
    miss, nas = GB.check(blocks); GB.verify_document(doc)
    total = sum(len(v) for v in GB.MATRIX.values())
    print(f'Bloques obligatorios: {total}; faltantes: {len(miss)} {miss}; n/a: {len(nas)} {nas}; textos obligatorios: OK')
    print(GB.matriz_control(blocks)); return 1 if miss else 0
if __name__ == '__main__': sys.exit(main())
