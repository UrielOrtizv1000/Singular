import { PAGINAS, CLAVES, TOTAL_BLOQUES } from './blocks.js';

/**
 * Matriz de control: ✓ / n/a / falta por bloque y página.
 * @param {import('../types').Report} report
 * @returns {import('../types').Verificacion}
 */
export function verificarBloques(report) {
  const blocks = report?.blocks ?? {};
  const avisos = [];
  const paginas = PAGINAS.map((p) => {
    const filas = p.bloques.map(([b]) => {
      const clave = `${p.n}.${b}`;
      const bl = blocks[clave];
      /** @type {'ok'|'n/a'|'falta'|'invalido'} */
      let estado = 'falta';
      if (bl && typeof bl === 'object') {
        if (bl.estado === 'ok' && typeof bl.texto === 'string') estado = 'ok';
        else if (bl.estado === 'n/a') {
          estado = 'n/a';
          if (!bl.motivo) avisos.push(`${clave}: bloque n/a sin motivo`);
        } else estado = 'invalido';
      }
      if (estado === 'falta') avisos.push(`${clave}: falta el bloque obligatorio`);
      if (estado === 'invalido') avisos.push(`${clave}: estado o texto inválido`);
      return { clave, bloque: b, titulo: bl?.titulo || b, estado, motivo: bl?.motivo ?? null };
    });
    const cuenta = (e) => filas.filter((f) => f.estado === e).length;
    return { n: p.n, titulo: p.titulo, filas, ok: cuenta('ok'), na: cuenta('n/a'), faltan: cuenta('falta') + cuenta('invalido'), total: filas.length };
  });
  const desconocidos = Object.keys(blocks).filter((k) => !CLAVES.includes(k));
  desconocidos.forEach((k) => avisos.push(`${k}: clave no reconocida (no forma parte de los ${TOTAL_BLOQUES} bloques)`));
  const sum = (k) => paginas.reduce((a, p) => a + p[k], 0);
  return {
    total: TOTAL_BLOQUES,
    ok: sum('ok'),
    na: sum('na'),
    faltan: sum('faltan'),
    completo: sum('faltan') === 0,
    paginas,
    desconocidos,
    avisos,
  };
}
