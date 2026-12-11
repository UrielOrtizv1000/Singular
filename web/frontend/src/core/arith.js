import { esNum } from './format.js';

/**
 * Comprueba en el cliente las tres identidades del reporte. Nunca corrige el dato
 * declarado: si no coincide, devuelve 'discrepancia' con ambos valores.
 * @param {import('../types').ReportData} data
 * @returns {import('../types').Comprobacion[]}
 */
export function verificarAritmetica(data) {
  const s = data?.scenarios ?? /** @type {any} */ ({});
  const m = data?.market ?? /** @type {any} */ ({});
  return [
    comprobar('po', 'PO = UPA × múltiplo', s.po, [s.upa_base, s.multiplo_base], (u, x) => u * x, 'rel', 0.005, 'usd',
      ['UPA base', 'Múltiplo base']),
    comprobar('potencial', 'Potencial = PO ÷ precio − 1', s.potencial, [s.po, m.precio], (po, p) => po / p - 1, 'abs', 0.001, 'pct_signo',
      ['PO', 'Precio']),
    comprobar('cap', 'Capitalización = acciones × precio', m.capitalizacion_m, [m.acciones_m, m.precio], (a, p) => a * p, 'rel', 0.005, 'usd_m',
      ['Acciones (m)', 'Precio']),
  ];
}

/**
 * @param {string} id @param {string} formula @param {unknown} declarado @param {unknown[]} entradas
 * @param {(...a:number[])=>number} fn @param {'rel'|'abs'} modo @param {number} tol
 * @param {import('../types').Formato} formato @param {string[]} nombres
 * @returns {import('../types').Comprobacion}
 */
export function comprobar(id, formula, declarado, entradas, fn, modo, tol, formato, nombres) {
  const base = { id, formula, formato, tolerancia: tol, modo, entradas: entradas.map((v, i) => ({ nombre: nombres[i], valor: esNum(v) ? v : null })) };
  if (!esNum(declarado) || !entradas.every(esNum)) {
    return { ...base, estado: 'sin_dato', declarado: esNum(declarado) ? declarado : null, calculado: null, diferencia: null };
  }
  const calculado = fn(.../** @type {number[]} */ (entradas));
  const diferencia = modo === 'rel' ? (declarado - calculado) / calculado : declarado - calculado;
  return { ...base, estado: Math.abs(diferencia) <= tol + 1e-12 ? 'ok' : 'discrepancia', declarado, calculado, diferencia };
}

/** Retorno esperado ponderado; exige que las probabilidades sumen 100 %. @param {import('../types').Caso[]} casos */
export function esperado(casos) {
  const ok = casos.every((c) => esNum(c.prob) && esNum(c.precio));
  if (!ok || !casos.length) return { precio: null, sumaProb: null, sumaOk: false };
  const sumaProb = casos.reduce((a, c) => a + /** @type {number} */ (c.prob), 0);
  const precio = casos.reduce((a, c) => a + /** @type {number} */ (c.prob) * /** @type {number} */ (c.precio), 0);
  return { precio: Math.abs(sumaProb - 1) < 1e-9 ? precio : null, sumaProb, sumaOk: Math.abs(sumaProb - 1) < 1e-9 };
}

/** @param {(number|null)[]} xs */
export function mediana(xs) {
  const v = xs.filter(esNum).sort((a, b) => a - b);
  if (!v.length) return null;
  const k = Math.floor(v.length / 2);
  return v.length % 2 ? v[k] : (v[k - 1] + v[k]) / 2;
}
