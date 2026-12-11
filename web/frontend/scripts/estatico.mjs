// Genera public/reports.json (lista [{id, report}]) a partir de ../reports para el despliegue estático (GitHub Pages).
import fs from 'node:fs';
import path from 'node:path';
const dir = path.resolve(process.argv[2] ?? '../reports');
const lista = fs.readdirSync(dir, { withFileTypes: true })
  .filter((d) => d.isDirectory() && fs.existsSync(path.join(dir, d.name, 'report.json')))
  .map((d) => ({ id: d.name, report: JSON.parse(fs.readFileSync(path.join(dir, d.name, 'report.json'), 'utf8')) }));
fs.mkdirSync('public', { recursive: true });
fs.writeFileSync('public/reports.json', JSON.stringify(lista));
console.log(`public/reports.json: ${lista.length} reportes`);
