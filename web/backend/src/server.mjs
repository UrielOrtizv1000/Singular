import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { abrirDb, sembrar, contar } from './db.mjs';
import { crearApp } from './app.mjs';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const raiz = path.resolve(aqui, '..', '..');
const PORT = Number(process.env.PORT ?? 8790);
const DB_PATH = process.env.DB_PATH ?? path.join(raiz, 'backend', 'data', 'singular.db');
const REPORTS_DIR = process.env.REPORTS_DIR ?? path.join(raiz, 'reports');
const STATIC_DIR = process.env.STATIC_DIR ?? path.join(raiz, 'frontend', 'dist');

const db = abrirDb(DB_PATH);
const { n, errores } = sembrar(db, REPORTS_DIR);
for (const e of errores) console.warn('semilla omitida →', e);
console.log(`Singular: ${n} reportes sembrados desde ${REPORTS_DIR}; ${contar(db)} en la base`);
if (!process.env.ADMIN_TOKEN) console.log('ADMIN_TOKEN no definido: la API es de solo lectura');

crearApp({ db, staticDir: STATIC_DIR, adminToken: process.env.ADMIN_TOKEN }).listen(PORT, '0.0.0.0', () => console.log(`Singular escuchando en http://0.0.0.0:${PORT}`));
