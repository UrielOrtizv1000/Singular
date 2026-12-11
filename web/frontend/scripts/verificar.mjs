// Verifica los report.json de ../reports con el mismo cargador que usa el navegador.
import fs from 'node:fs';
import path from 'node:path';
import { cargarReportes } from '../src/core/loader.js';

const dir = path.resolve(process.argv[2] ?? '../reports');
const mods = {};
for (const d of fs.readdirSync(dir)) {
  const f = path.join(dir, d, 'report.json');
  if (fs.existsSync(f)) mods[`../reports/${d}/report.json`] = JSON.parse(fs.readFileSync(f, 'utf8'));
}
const cat = cargarReportes(mods);
let malos = 0;
for (const e of cat.reportes) {
  const v = e.verificacion;
  const disc = e.aritmetica.filter((a) => a.estado === 'discrepancia');
  const sin = e.aritmetica.filter((a) => a.estado === 'sin_dato');
  console.log(`${e.id}: bloques ${v.ok} ok / ${v.na} n/a / ${v.faltan} faltan · aritmética ${e.aritmetica.length - disc.length - sin.length} ok, ${disc.length} discrepan, ${sin.length} sin dato · avisos ${e.avisos.length + v.avisos.length}`);
  for (const a of disc) console.log(`   ✗ ${a.id}: declarado ${a.declarado} vs calculado ${a.calculado}`);
  for (const a of v.avisos) console.log(`   ! ${a}`);
  if (!v.completo || disc.length) malos++;
}
for (const x of cat.errores) console.log('ERROR', x.ruta, x.error);
process.exit(malos || cat.errores.length ? 1 : 0);
