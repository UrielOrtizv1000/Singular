import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { listar, obtener, guardar, borrar, validar, contar } from './db.mjs';

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.png': 'image/png', '.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8' };
const CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";
const MAX_BODY = 5 * 1024 * 1024;

function iguales(a, b) {
  const x = Buffer.from(a), y = Buffer.from(b);
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

export function crearApp({ db, staticDir, adminToken }) {
  const base = { 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': CSP };

  function enviar(req, res, estado, cuerpo, tipo, extra = {}) {
    const buf = Buffer.isBuffer(cuerpo) ? cuerpo : Buffer.from(cuerpo);
    const h = { ...base, 'Content-Type': tipo, ...extra };
    if (buf.length > 1024 && /\bgzip\b/.test(req.headers['accept-encoding'] ?? '')) {
      const z = zlib.gzipSync(buf); res.writeHead(estado, { ...h, 'Content-Encoding': 'gzip', Vary: 'Accept-Encoding', 'Content-Length': z.length }); res.end(req.method === 'HEAD' ? undefined : z); return;
    }
    res.writeHead(estado, { ...h, 'Content-Length': buf.length }); res.end(req.method === 'HEAD' ? undefined : buf);
  }
  const json = (req, res, estado, obj, extra) => enviar(req, res, estado, JSON.stringify(obj), MIME['.json'], { 'Cache-Control': 'no-cache', ...extra });
  const error = (req, res, estado, msg) => json(req, res, estado, { error: msg });

  function autorizado(req) {
    if (!adminToken) return false;
    const m = /^Bearer (.+)$/.exec(req.headers.authorization ?? '');
    return !!m && iguales(m[1], adminToken);
  }
  function leerCuerpo(req) {
    return new Promise((ok, fail) => {
      let n = 0; const trozos = [];
      req.on('data', (c) => { n += c.length; if (n > MAX_BODY) { fail(Object.assign(new Error('cuerpo demasiado grande'), { estado: 413 })); req.destroy(); } else trozos.push(c); });
      req.on('end', () => ok(Buffer.concat(trozos).toString('utf8')));
      req.on('error', fail);
    });
  }

  async function api(req, res, url) {
    const ruta = url.pathname.replace(/\/+$/, '');
    if (ruta === '/api/health') return json(req, res, 200, { ok: true, reportes: contar(db) });
    if (ruta === '/api/reports' && (req.method === 'GET' || req.method === 'HEAD')) return json(req, res, 200, listar(db));
    const m = /^\/api\/reports\/([A-Za-z0-9.\-_]+)$/.exec(ruta);
    if (!m) return error(req, res, 404, 'ruta no encontrada');
    const id = m[1];
    if (req.method === 'GET' || req.method === 'HEAD') {
      const rep = obtener(db, id);
      return rep ? json(req, res, 200, { id, report: rep }) : error(req, res, 404, `no existe el reporte ${id}`);
    }
    if (req.method === 'PUT' || req.method === 'DELETE') {
      if (!adminToken) return error(req, res, 403, 'escritura deshabilitada: define ADMIN_TOKEN en el servidor');
      if (!autorizado(req)) return error(req, res, 401, 'token inválido');
      if (req.method === 'DELETE') return borrar(db, id) ? json(req, res, 200, { ok: true }) : error(req, res, 404, `no existe el reporte ${id}`);
      let rep;
      try { rep = JSON.parse(await leerCuerpo(req)); } catch (e) { return error(req, res, e.estado ?? 400, e.estado ? e.message : 'JSON inválido'); }
      const e = validar(id, rep);
      if (e) return error(req, res, 422, e);
      guardar(db, id, rep, 'api');
      return json(req, res, 200, { ok: true, id });
    }
    return error(req, res, 405, 'método no permitido');
  }

  function estatico(req, res, url) {
    if (!staticDir || !fs.existsSync(staticDir)) return error(req, res, 404, 'frontend no compilado (npm run build en frontend/)');
    let rel; try { rel = decodeURIComponent(url.pathname); } catch { return error(req, res, 400, 'ruta inválida'); }
    let f = path.resolve(staticDir, '.' + path.posix.normalize('/' + rel));
    if (!f.startsWith(path.resolve(staticDir))) return error(req, res, 403, 'acceso denegado');
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(staticDir, 'index.html'); // SPA (rutas con #, pero por si acaso)
    const ext = path.extname(f).toLowerCase();
    const cache = /\/assets\//.test(f.replaceAll('\\', '/')) ? 'public, max-age=31536000, immutable' : 'no-cache';
    return enviar(req, res, 200, fs.readFileSync(f), MIME[ext] ?? 'application/octet-stream', { 'Cache-Control': cache });
  }

  return http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');
      if (url.pathname.startsWith('/api/')) return await api(req, res, url);
      if (req.method !== 'GET' && req.method !== 'HEAD') return error(req, res, 405, 'método no permitido');
      return estatico(req, res, url);
    } catch (e) {
      console.error(e);
      if (!res.headersSent) error(req, res, 500, 'error interno');
    }
  });
}
