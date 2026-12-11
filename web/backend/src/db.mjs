import { DatabaseSync } from 'node:sqlite';
import fs from 'node:fs';
import path from 'node:path';

export const ID_RE = /^[A-Z0-9.\-]+_\d{4}-\d{2}-\d{2}$/;

export function abrirDb(ruta) {
  if (ruta !== ':memory:') fs.mkdirSync(path.dirname(ruta), { recursive: true });
  const db = new DatabaseSync(ruta);
  db.exec(`PRAGMA journal_mode = WAL;
    CREATE TABLE IF NOT EXISTS reports (
      id TEXT PRIMARY KEY, ticker TEXT NOT NULL, fecha TEXT NOT NULL, version TEXT,
      json TEXT NOT NULL, origen TEXT NOT NULL DEFAULT 'api', actualizado TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS reports_ticker ON reports (ticker, fecha DESC);`);
  return db;
}

/** Valida la forma mínima del contrato; el detalle (73 bloques, aritmética) lo verifica el sitio. */
export function validar(id, rep) {
  if (!ID_RE.test(id)) return 'id inválido: debe ser <TICKER>_<AAAA-MM-DD>';
  if (!rep || typeof rep !== 'object') return 'el cuerpo debe ser un objeto JSON';
  for (const k of ['meta', 'data', 'blocks']) if (!rep[k] || typeof rep[k] !== 'object') return `falta la sección «${k}»`;
  if (typeof rep.meta.ticker !== 'string' || typeof rep.meta.fecha_corte !== 'string') return 'meta.ticker y meta.fecha_corte son obligatorios';
  if (`${rep.meta.ticker}_${rep.meta.fecha_corte.slice(0, 10)}` !== id) return 'el id no coincide con meta.ticker_meta.fecha_corte';
  return null;
}

export function guardar(db, id, rep, origen = 'api') {
  db.prepare(`INSERT INTO reports (id, ticker, fecha, version, json, origen, actualizado) VALUES (?,?,?,?,?,?,?)
    ON CONFLICT(id) DO UPDATE SET json=excluded.json, version=excluded.version, origen=excluded.origen, actualizado=excluded.actualizado`)
    .run(id, rep.meta.ticker, rep.meta.fecha_corte.slice(0, 10), String(rep.meta.version ?? ''), JSON.stringify(rep), origen, new Date().toISOString());
}

/** Carga reports/<ID>/report.json (semillas del repositorio). Los archivos mandan sobre lo sembrado antes. */
export function sembrar(db, dir) {
  let n = 0; const errores = [];
  if (!fs.existsSync(dir)) return { n, errores };
  for (const id of fs.readdirSync(dir)) {
    const f = path.join(dir, id, 'report.json');
    if (!fs.existsSync(f)) continue;
    try {
      const rep = JSON.parse(fs.readFileSync(f, 'utf8'));
      const e = validar(id, rep);
      if (e) { errores.push(`${id}: ${e}`); continue; }
      guardar(db, id, rep, 'semilla'); n++;
    } catch (err) { errores.push(`${id}: ${err.message}`); }
  }
  return { n, errores };
}

export const listar = (db) => db.prepare('SELECT id, json FROM reports ORDER BY fecha DESC, ticker ASC').all().map((r) => ({ id: r.id, report: JSON.parse(r.json) }));
export const obtener = (db, id) => { const r = db.prepare('SELECT json FROM reports WHERE id = ?').get(id); return r ? JSON.parse(r.json) : null; };
export const borrar = (db, id) => db.prepare('DELETE FROM reports WHERE id = ?').run(id).changes > 0;
export const contar = (db) => db.prepare('SELECT COUNT(*) AS n FROM reports').get().n;
