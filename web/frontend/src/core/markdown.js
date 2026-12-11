// Markdown mínimo para los textos editoriales: párrafos, listas (- / 1.), **negrita**, *cursiva*.
// Devuelve un árbol plano (sin HTML) para que cualquier renderizador lo pinte sin innerHTML.

/** @typedef {{t:string, b?:boolean, i?:boolean}} Seg */
/** @typedef {{tipo:'p'|'ul'|'ol', items:Seg[][], esP:boolean, esUl:boolean, esOl:boolean}} Nodo */

/** @param {string} linea @returns {Seg[]} */
export function inline(linea) {
  /** @type {Seg[]} */
  const out = [];
  const re = /(\*\*([^*]+)\*\*|\*([^*]+)\*)/g;
  let last = 0, m;
  while ((m = re.exec(linea))) {
    if (m.index > last) out.push({ t: linea.slice(last, m.index) });
    if (m[2] !== undefined) out.push({ t: m[2], b: true });
    else out.push({ t: m[3], i: true });
    last = m.index + m[0].length;
  }
  if (last < linea.length) out.push({ t: linea.slice(last) });
  return out;
}

/** @param {string} md @returns {Nodo[]} */
export function parseMarkdown(md) {
  if (!md) return [];
  /** @type {Nodo[]} */
  const nodos = [];
  /** @param {'p'|'ul'|'ol'} tipo */
  const nuevo = (tipo) => ({ tipo, items: [], esP: tipo === 'p', esUl: tipo === 'ul', esOl: tipo === 'ol' });
  /** @type {Nodo|null} */
  let actual = null;
  for (const cruda of md.replace(/\r/g, '').split('\n')) {
    const l = cruda.trim();
    if (!l) { actual = null; continue; }
    const ul = /^[-*]\s+(.*)$/.exec(l);
    const ol = /^\d+[.)]\s+(.*)$/.exec(l);
    const tipo = ul ? 'ul' : ol ? 'ol' : 'p';
    const texto = ul ? ul[1] : ol ? ol[1] : l;
    if (!actual || actual.tipo !== tipo) { actual = nuevo(tipo); nodos.push(actual); if (tipo === 'p') { actual.items.push(inline(texto)); continue; } }
    else if (tipo === 'p') { actual.items[0].push({ t: ' ' }, ...inline(texto)); continue; }
    actual.items.push(inline(texto));
  }
  return nodos;
}
