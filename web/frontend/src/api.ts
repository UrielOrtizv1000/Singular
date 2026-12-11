import { cargarReportes } from './core/loader.js';
import type { Catalogo } from './types';

/** Pide los reportes al backend y los valida con el mismo cargador de siempre (no confía en el servidor). */
export async function cargarCatalogo(): Promise<Catalogo> {
  const res = await fetch('/api/reports', { headers: { Accept: 'application/json' } });
  if (!res.ok) throw new Error(`HTTP ${res.status} al pedir /api/reports`);
  const lista = (await res.json()) as { id: string; report: unknown }[];
  const modulos: Record<string, unknown> = {};
  for (const { id, report } of lista) modulos[`reports/${id}/report.json`] = report;
  return cargarReportes(modulos) as Catalogo;
}
