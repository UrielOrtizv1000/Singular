import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { abrirDb, sembrar } from '../src/db.mjs';
import { crearApp } from '../src/app.mjs';

const REPORTS = path.resolve(import.meta.dirname, '..', '..', 'reports');
const estatico = fs.mkdtempSync(path.join(os.tmpdir(), 'sg-'));
fs.writeFileSync(path.join(estatico, 'index.html'), '<!doctype html><title>x</title>');

async function levantar(adminToken) {
  const db = abrirDb(':memory:'); sembrar(db, REPORTS);
  const srv = crearApp({ db, staticDir: estatico, adminToken }); await new Promise((r) => srv.listen(0, r));
  return { url: `http://127.0.0.1:${srv.address().port}`, cerrar: () => srv.close() };
}

test('siembra los reportes del repositorio y los sirve', async () => {
  const s = await levantar(); 
  const h = await (await fetch(s.url + '/api/health')).json();
  assert.equal(h.ok, true); assert.ok(h.reportes >= 7);
  const lista = await (await fetch(s.url + '/api/reports')).json();
  assert.ok(lista.every((x) => x.id && x.report.meta.ticker && x.report.blocks));
  const nflx = await (await fetch(s.url + '/api/reports/NFLX_2026-12-10')).json();
  assert.equal(nflx.report.meta.ticker, 'NFLX');
  assert.equal((await fetch(s.url + '/api/reports/NOPE_2026-01-01')).status, 404);
  s.cerrar();
});

test('escritura: deshabilitada sin token, protegida con token, valida la forma', async () => {
  let s = await levantar();
  assert.equal((await fetch(s.url + '/api/reports/X_2026-01-01', { method: 'PUT', body: '{}' })).status, 403); s.cerrar();
  s = await levantar('secreto');
  const put = (id, body, tok) => fetch(s.url + '/api/reports/' + id, { method: 'PUT', body: JSON.stringify(body), headers: tok ? { Authorization: 'Bearer ' + tok } : {} });
  const rep = { meta: { ticker: 'TEST', fecha_corte: '2026-12-10' }, data: {}, blocks: {} };
  assert.equal((await put('TEST_2026-12-10', rep)).status, 401);
  assert.equal((await put('TEST_2026-12-10', rep, 'malo')).status, 401);
  assert.equal((await put('TEST_2026-12-11', rep, 'secreto')).status, 422);
  assert.equal((await put('TEST_2026-12-10', { meta: {} }, 'secreto')).status, 422);
  assert.equal((await put('TEST_2026-12-10', rep, 'secreto')).status, 200);
  assert.equal((await (await fetch(s.url + '/api/reports/TEST_2026-12-10')).json()).report.meta.ticker, 'TEST');
  assert.equal((await fetch(s.url + '/api/reports/TEST_2026-12-10', { method: 'DELETE', headers: { Authorization: 'Bearer secreto' } })).status, 200);
  s.cerrar();
});

test('estáticos: index, sin salida del directorio, cabeceras de seguridad', async () => {
  const s = await levantar();
  const r = await fetch(s.url + '/'); assert.equal(r.status, 200); assert.match(r.headers.get('content-security-policy'), /default-src 'self'/);
  const t = await fetch(s.url + '/..%2f..%2fpackage.json'); assert.notEqual(await t.text(), fs.readFileSync(path.resolve(import.meta.dirname, '..', 'package.json'), 'utf8'));
  s.cerrar();
});
