import { describe, it, expect } from 'vitest';
import { cargarReportes, filtrarIndice, validarForma } from './loader.js';
import ejemplo from '../../test-fixtures/EJEMPLO_2026-12-09/report.json';
import anterior from '../../test-fixtures/EJEMPLO_2026-11-18/report.json';

const clonar = <T,>(x: T): T => JSON.parse(JSON.stringify(x));

describe('cargarReportes', () => {
  it('carga el reporte EJEMPLO y deriva id, ticker y fecha de la carpeta', () => {
    const { reportes, errores } = cargarReportes({ '../reports/EJEMPLO_2026-12-09/report.json': ejemplo });
    expect(errores).toEqual([]);
    expect(reportes).toHaveLength(1);
    expect(reportes[0]).toMatchObject({ id: 'EJEMPLO_2026-12-09', ticker: 'EJEMPLO', fecha: '2026-12-09' });
    expect(reportes[0].avisos).toEqual([]);
  });

  it('acepta módulos con export default (import.meta.glob sin import:"default")', () => {
    const { reportes } = cargarReportes({ '/reports/EJEMPLO_2026-12-09/report.json': { default: ejemplo } });
    expect(reportes).toHaveLength(1);
  });

  it('agrupa versiones del mismo ticker, de la más reciente a la más antigua', () => {
    const { reportes } = cargarReportes({
      'reports/EJEMPLO_2026-11-18/report.json': anterior,
      'reports/EJEMPLO_2026-12-09/report.json': ejemplo,
    });
    expect(reportes.map((r) => r.id)).toEqual(['EJEMPLO_2026-12-09', 'EJEMPLO_2026-11-18']);
    expect(reportes[1].versiones.map((v) => v.fecha)).toEqual(['2026-12-09', '2026-11-18']);
    expect(filtrarIndice(reportes)).toHaveLength(1);
    expect(filtrarIndice(reportes, { todas: true })).toHaveLength(2);
    expect(filtrarIndice(reportes, { todas: true, orden: 'asc' })[0].fecha).toBe('2026-11-18');
  });

  it('filtra por ticker o empresa sin distinguir mayúsculas', () => {
    const { reportes } = cargarReportes({ 'reports/EJEMPLO_2026-12-09/report.json': ejemplo });
    expect(filtrarIndice(reportes, { q: 'cómputo' })).toHaveLength(1);
    expect(filtrarIndice(reportes, { q: 'zzz' })).toHaveLength(0);
  });

  it('rechaza carpetas mal nombradas y JSON sin secciones, sin lanzar', () => {
    const sinBlocks = clonar(ejemplo) as any;
    delete sinBlocks.blocks;
    const { reportes, errores } = cargarReportes({
      'reports/ejemplo-sin-fecha/report.json': ejemplo,
      'reports/EJEMPLO_2026-12-10/report.json': sinBlocks,
    });
    expect(reportes).toHaveLength(0);
    expect(errores.map((e) => e.error)).toEqual([
      'La carpeta debe llamarse <TICKER>_<AAAA-MM-DD>',
      'Falta la sección «blocks»',
    ]);
  });

  it('avisa si meta no coincide con el nombre de la carpeta', () => {
    const { reportes } = cargarReportes({ 'reports/EJEMPLO_2026-12-10/report.json': ejemplo });
    expect(reportes[0].avisos[0]).toMatch(/fecha_corte/);
  });

  it('validarForma exige meta.ticker y meta.fecha_corte', () => {
    expect(validarForma(null)).toMatch(/objeto/);
    expect(validarForma({ meta: { ticker: 1 }, data: {}, blocks: {} })).toMatch(/ticker/);
    expect(validarForma(ejemplo)).toBeNull();
  });
});
