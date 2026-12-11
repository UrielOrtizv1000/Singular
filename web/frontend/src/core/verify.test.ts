import { describe, it, expect } from 'vitest';
import { verificarBloques } from './verify.js';
import { verificarAritmetica, esperado } from './arith.js';
import { CLAVES, TOTAL_BLOQUES } from './blocks.js';
import { fecha, usd, pct, mult, formatear } from './format.js';
import { construirPaginas } from './views.js';
import ejemplo from '../../test-fixtures/EJEMPLO_2026-12-09/report.json';
import anterior from '../../test-fixtures/EJEMPLO_2026-11-18/report.json';

const clonar = <T,>(x: T): T => JSON.parse(JSON.stringify(x));

describe('catálogo de bloques', () => {
  it('tiene 73 claves únicas en 9 páginas', () => {
    expect(TOTAL_BLOQUES).toBe(73);
    expect(new Set(CLAVES).size).toBe(73);
    expect(new Set(CLAVES.map((c) => c.split('.')[0]))).toEqual(new Set(['1', '2', '3', '4', '5', '6', '7', '8', '9']));
  });
});

describe('verificarBloques', () => {
  it('EJEMPLO está completo: 71 ✓ y 2 n/a con motivo', () => {
    const v = verificarBloques(ejemplo as any);
    expect(v).toMatchObject({ total: 73, ok: 71, na: 2, faltan: 0, completo: true });
    expect(v.avisos).toEqual([]);
    expect(v.paginas.map((p) => p.total)).toEqual([12, 7, 8, 9, 8, 6, 8, 11, 4]);
  });

  it('la versión anterior marca los dos bloques faltantes', () => {
    const v = verificarBloques(anterior as any);
    expect(v.completo).toBe(false);
    expect(v.faltan).toBe(2);
    expect(v.avisos).toEqual(['2.calidad_utilidades: falta el bloque obligatorio', '9.divergencias: falta el bloque obligatorio']);
  });

  it('avisa n/a sin motivo, estado inválido y claves desconocidas', () => {
    const r = clonar(ejemplo) as any;
    delete r.blocks['5.banda_marca'].motivo;
    r.blocks['1.titular'].estado = 'pendiente';
    r.blocks['10.extra'] = { titulo: 'x', texto: '', estado: 'ok' };
    const v = verificarBloques(r);
    expect(v.avisos).toContain('5.banda_marca: bloque n/a sin motivo');
    expect(v.avisos).toContain('1.titular: estado o texto inválido');
    expect(v.desconocidos).toEqual(['10.extra']);
    expect(v.completo).toBe(false);
  });
});

describe('verificarAritmetica', () => {
  it('EJEMPLO cuadra: PO, potencial y capitalización', () => {
    const c = verificarAritmetica((ejemplo as any).data);
    expect(c.map((x) => [x.id, x.estado])).toEqual([['po', 'ok'], ['potencial', 'ok'], ['cap', 'ok']]);
  });

  it('muestra la discrepancia en lugar de corregirla', () => {
    const d = clonar((ejemplo as any).data);
    d.scenarios.po = 110;
    const po = verificarAritmetica(d)[0];
    expect(po.estado).toBe('discrepancia');
    expect(po.declarado).toBe(110);
    expect(po.calculado).toBeCloseTo(102.4);
  });

  it('un null no se rellena con 0: queda sin dato', () => {
    const d = clonar((ejemplo as any).data);
    d.market.acciones_m = null;
    const cap = verificarAritmetica(d)[2];
    expect(cap).toMatchObject({ estado: 'sin_dato', calculado: null });
  });

  it('el retorno esperado exige probabilidades que sumen 100 %', () => {
    const casos = (ejemplo as any).data.scenarios.casos;
    expect(esperado(casos).precio).toBeCloseTo(0.25 * 41 + 0.55 * 102.4 + 0.2 * 164);
    expect(esperado(casos.map((c: any) => ({ ...c, prob: 0.3 }))).sumaOk).toBe(false);
  });
});

describe('formatos', () => {
  it('usa «Mes DD, AAAA», US$, un decimal en % y «x»', () => {
    expect(fecha('2026-12-09')).toBe('Diciembre 09, 2026');
    expect(usd(1234.5)).toBe('US$1,234.50');
    expect(pct(0.318, true)).toBe('+31.8%');
    expect(mult(14)).toBe('14.0x');
    expect(formatear(null, 'usd')).toBe('sin dato');
  });
});

describe('construirPaginas', () => {
  it('produce 9 páginas con los 73 bloques y piezas sin «NaN»', () => {
    const p = construirPaginas(ejemplo as any);
    expect(p).toHaveLength(9);
    expect(p.flatMap((x) => x.bloques)).toHaveLength(73);
    expect(JSON.stringify(p)).not.toMatch(/NaN|undefined/);
  });
});
