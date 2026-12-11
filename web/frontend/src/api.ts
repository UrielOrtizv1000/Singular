import { cargarReportes } from './core/loader.js';
import type { Catalogo } from './types';

/** Pide los reportes al backend y los valida con el mismo cargador de siempre (no confía en el servidor). */
export async function cargarCatalogo(): Promise<Catalogo> {
  // Con backend: /api/reports. Sin backend (GitHub Pages): reports.json estático generado en el build.
  let res: Response | null = null;
  try { res = await fetch('/api/reports', { headers: { Accept: 'application/json' } }); } catch { res = null; }
  const esJson = !!res && res.ok && (res.headers.get('content-type') ?? '').includes('json');
  if (!res || !esJson) res = await fetch(`${import.meta.env.BASE_URL}reports.json`);
  if (!res.ok) throw new Error(`HTTP ${res.status} al pedir los reportes`);
  const lista = (await res.json()) as { id: string; report: unknown }[];
  const modulos: Record<string, unknown> = {};
  for (const { id, report } of lista) modulos[`reports/${id}/report.json`] = report;
  return cargarReportes(modulos) as Catalogo;
}
