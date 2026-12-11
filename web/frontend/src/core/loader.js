import { verificarBloques } from './verify.js';
import { verificarAritmetica } from './arith.js';

const RUTA = /reports\/([A-Z0-9.\-]+)_(\d{4}-\d{2}-\d{2})\/report\.json$/;

/**
 * Convierte el resultado de import.meta.glob (ruta → JSON) en reportes validados.
 * No lanza: los reportes mal formados se devuelven en `errores` para mostrarlos.
 * @param {Record<string, unknown>} modulos
 * @returns {import('../types').Catalogo}
 */
export function cargarReportes(modulos) {
  /** @type {import('../types').EntradaReporte[]} */
  const reportes = [];
  /** @type {{ruta:string, error:string}[]} */
  const errores = [];
  for (const [ruta, mod] of Object.entries(modulos)) {
    const json = /** @type {any} */ (mod && typeof mod === 'object' && 'default' in mod ? /** @type {any} */ (mod).default : mod);
    const m = RUTA.exec(ruta);
    if (!m) { errores.push({ ruta, error: 'La carpeta debe llamarse <TICKER>_<AAAA-MM-DD>' }); continue; }
    const [, ticker, fechaCarpeta] = m;
    const problema = validarForma(json);
    if (problema) { errores.push({ ruta, error: problema }); continue; }
    const avisos = [];
    if (json.meta.ticker !== ticker) avisos.push(`meta.ticker (${json.meta.ticker}) no coincide con la carpeta (${ticker})`);
    if (String(json.meta.fecha_corte).slice(0, 10) !== fechaCarpeta) avisos.push(`meta.fecha_corte (${json.meta.fecha_corte}) no coincide con la carpeta (${fechaCarpeta})`);
    const verificacion = verificarBloques(json);
    const aritmetica = verificarAritmetica(json.data);
    reportes.push({
      id: `${ticker}_${fechaCarpeta}`,
      ticker,
      fecha: fechaCarpeta,
      ruta,
      report: json,
      verificacion,
      aritmetica,
      avisos,
      versiones: [],
    });
  }
  // Historial: todas las carpetas del mismo ticker, de la más reciente a la más antigua.
  const porTicker = new Map();
  for (const r of reportes) porTicker.set(r.ticker, [...(porTicker.get(r.ticker) ?? []), r]);
  for (const lista of porTicker.values()) {
    lista.sort((a, b) => b.fecha.localeCompare(a.fecha));
    const resumen = lista.map((r) => ({ id: r.id, fecha: r.fecha, version: r.report.meta.version ?? null, modo: r.report.meta.modo, cambio: r.report.meta.cambio ?? null }));
    for (const r of lista) r.versiones = resumen;
  }
  reportes.sort((a, b) => b.fecha.localeCompare(a.fecha) || a.ticker.localeCompare(b.ticker));
  return { reportes, errores };
}

/** @param {any} j @returns {string|null} */
export function validarForma(j) {
  if (!j || typeof j !== 'object') return 'El archivo no es un objeto JSON';
  for (const k of ['meta', 'data', 'blocks']) if (!j[k] || typeof j[k] !== 'object') return `Falta la sección «${k}»`;
  if (typeof j.meta.ticker !== 'string') return 'meta.ticker debe ser texto';
  if (typeof j.meta.fecha_corte !== 'string') return 'meta.fecha_corte debe ser texto AAAA-MM-DD';
  return null;
}

/**
 * Último reporte por ticker, con filtro de texto y orden por fecha.
 * @param {import('../types').EntradaReporte[]} reportes
 * @param {{q?:string, orden?:'desc'|'asc', todas?:boolean}} [op]
 */
export function filtrarIndice(reportes, op = {}) {
  const q = (op.q ?? '').trim().toLowerCase();
  let lista = op.todas ? reportes : reportes.filter((r) => r.versiones[0]?.id === r.id);
  if (q) lista = lista.filter((r) => `${r.ticker} ${r.report.meta.empresa ?? ''}`.toLowerCase().includes(q));
  return [...lista].sort((a, b) => (op.orden === 'asc' ? a.fecha.localeCompare(b.fecha) : b.fecha.localeCompare(a.fecha)));
}
