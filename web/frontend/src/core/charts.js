// Escenas SVG declarativas (sin librerías). Cada constructor devuelve {w,h,els,alt};
// los colores son nombres de token que el renderizador convierte en var(--c-<nombre>),
// así ambas paletas (clara/oscura) funcionan. Nunca se dibuja un punto para un null.
//
// Propiedades opcionales que un renderizador puede aprovechar (y que puede ignorar sin romper nada):
//   o     opacidad          fade  trazo que se desvanece en los extremos
//   glow  halo difuminado   draw  animación de trazo     grow / growX  animación de barras
import { esNum, usd, usdMM, pct, mult, fechaCorta, fecha } from './format.js';
import { mediana } from './arith.js';

const PALETA = ['teal', 'coral', 'turquesa', 'marino', 'lavanda', 'verde'];

/** @param {number} x @param {number} y @param {string} txt @param {{a?:string,sz?:number,w?:number,f?:string,o?:number}} [o] */
const T = (x, y, txt, o = {}) => ({ t: 'text', x, y, txt, a: o.a ?? 'start', sz: o.sz ?? 11, w: o.w ?? 400, f: o.f ?? 'ink', o: o.o ?? 1 });
/** @param {number} x1 @param {number} y1 @param {number} x2 @param {number} y2 @param {string} s @param {{sw?:number,dash?:string,o?:number}} [o] */
const L = (x1, y1, x2, y2, s, o = {}) => ({ t: 'line', x1, y1, x2, y2, s, sw: o.sw ?? 1, dash: o.dash ?? null, o: o.o ?? 1 });
/** @param {number} x @param {number} y @param {number} w @param {number} h @param {string} f @param {{o?:number,hatch?:boolean,rx?:number,grow?:boolean,growX?:boolean,k?:number}} [o] */
const R = (x, y, w, h, f, o = {}) => ({ t: 'rect', x, y, w: Math.max(0, w), h: Math.max(0, h), f, o: o.o ?? 1, hatch: !!o.hatch, rx: Math.min(o.rx ?? 0, Math.max(0, w) / 2, Math.max(0, h) / 2), grow: !!o.grow, growX: !!o.growX, k: o.k ?? 0 });

/** @param {number} d0 @param {number} d1 @param {number} r0 @param {number} r1 */
export const escala = (d0, d1, r0, r1) => (/** @type {number} */ v) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0);

/** @param {number} min @param {number} max */
export function ticks(min, max, n = 5) {
  const span = max - min || Math.abs(max) || 1;
  const s0 = span / n, mag = 10 ** Math.floor(Math.log10(s0)), e = s0 / mag;
  const step = (e >= 7.5 ? 10 : e >= 3.5 ? 5 : e >= 1.5 ? 2 : 1) * mag;
  const out = [];
  for (let v = Math.floor(min / step) * step; v <= Math.ceil(max / step) * step + step / 2; v += step) out.push(+v.toFixed(10));
  return out;
}

/** Rejilla punteada tenue con etiquetas. @param {number[]} tk @param {(v:number)=>number} y @param {number} x0 @param {number} x1 @param {(v:number)=>string} fmt */
function ejeY(tk, y, x0, x1, fmt) {
  return tk.flatMap((v) => [L(x0, y(v), x1, y(v), 'grid', { sw: 0.8, dash: '2 4' }), T(x0 - 6, y(v) + 4, fmt(v), { a: 'end', sz: 10, f: 'muted' })]);
}
/** Etiqueta de eje X; los extremos se atenúan. */
const etX = (/** @type {number} */ x, /** @type {number} */ y, /** @type {string} */ t, /** @type {number} */ k, /** @type {number} */ n) =>
  T(x, y, t, { a: 'middle', sz: 10.5, f: 'muted', o: k === 0 || k === n - 1 ? 0.45 : 1 });

/** Curva Catmull-Rom → Bézier. @param {number[][]} p */
export function suave(p) {
  const f = (/** @type {number[]} */ q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`;
  if (p.length < 3) return 'M' + p.map(f).join(' L');
  let d = `M${f(p[0])}`;
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[i - 1] || p[i], p1 = p[i], p2 = p[i + 1], p3 = p[i + 2] || p2;
    d += ` C${f([p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6])} ${f([p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6])} ${f(p2)}`;
  }
  return d;
}

/** Tramos sin null. @param {[number, number|null][]} pts @returns {number[][][]} */
function tramos(pts) {
  const segs = [];
  let cur = [];
  for (const [x, y] of pts) {
    if (esNum(y)) cur.push([x, y]);
    else if (cur.length) { segs.push(cur); cur = []; }
  }
  if (cur.length) segs.push(cur);
  return segs;
}

/**
 * Curva suave con halo y extremos desvanecidos; se corta en los null.
 * @param {[number, number|null][]} pts @param {string} s
 * @param {{sw?:number, dash?:string, glow?:boolean, fade?:boolean, suave?:boolean}} [o]
 */
function curva(pts, s, o = {}) {
  const els = [];
  for (const seg of tramos(pts)) {
    const d = o.suave === false ? 'M' + seg.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' L') : suave(seg);
    if (o.glow !== false && !o.dash) els.push({ t: 'path', d, f: null, s, sw: (o.sw ?? 2.4) * 2.6, o: 0.12, glow: true, fade: o.fade !== false });
    els.push({ t: 'path', d, f: null, s, sw: o.sw ?? 2.4, dash: o.dash ?? null, o: 1, fade: o.fade !== false && !o.dash, draw: !o.dash });
  }
  return els;
}

/** Píldora tintada (etiqueta de valor). @param {number} cx @param {number} y @param {string} txt @param {string} c @param {number} W */
export function pildora(cx, y, txt, c, W = 9999) {
  const w = txt.length * 6 + 20, h = 20;
  const x = Math.min(Math.max(cx - w / 2, 2), W - w - 2);
  return [R(x, y, w, h, c, { rx: 10, o: 0.13 }), T(x + w / 2, y + 14, txt, { a: 'middle', sz: 10.5, w: 500, f: c })];
}

/**
 * Marcador vertical con puntos huecos y píldoras apiladas arriba (como un tooltip fijo).
 * @param {number} x @param {number} yTop @param {number} yBase
 * @param {{y:number, c:string, txt:string}[]} pts @param {number} W
 */
function marcador(x, yTop, yBase, pts, W) {
  const els = [L(x, yTop, x, yBase, 'muted', { sw: 1, o: 0.45 })];
  pts.forEach((p, k) => els.push(...pildora(x, yTop - 24 - (pts.length - 1 - k) * 24, p.txt, p.c, W)));
  pts.forEach((p) => els.push({ t: 'circle', cx: x, cy: p.y, r: 5, f: 'bg', s: p.c, sw: 2.2 }));
  return els;
}

/** Leyenda horizontal. @param {{etiqueta:string, color:string, tipo?:'rect'|'linea'|'guiones'|'puntos'|'trama'}[]} items */
function leyenda(items, x, y) {
  const els = [];
  let cx = x;
  for (const it of items) {
    if (it.tipo === 'linea' || it.tipo === 'guiones' || it.tipo === 'puntos') els.push(L(cx, y - 4, cx + 18, y - 4, it.color, { sw: 2.4, dash: it.tipo === 'guiones' ? '5 3' : it.tipo === 'puntos' ? '1.5 2.5' : undefined }));
    else els.push(R(cx, y - 9, 10, 10, it.color, { hatch: it.tipo === 'trama', rx: 3 }));
    const dx = it.tipo === 'rect' || it.tipo === 'trama' || !it.tipo ? 15 : 24;
    els.push(T(cx + dx, y, it.etiqueta, { sz: 10.5, f: 'muted' }));
    cx += dx + it.etiqueta.length * 5.6 + 18;
  }
  return els;
}

/** Dona de mezcla. @param {{etiqueta:string, valor:number|null}[]} items @param {string} periodo */
export function dona(items, periodo) {
  const W = 480, H = 206, cx = 92, cy = 95, R0 = 78, r0 = 54;
  const validos = items.filter((i) => esNum(i.valor) && /** @type {number} */ (i.valor) > 0);
  const total = validos.reduce((a, i) => a + /** @type {number} */ (i.valor), 0);
  const els = [];
  let a = 0;
  validos.forEach((it, k) => {
    let a1 = a + (/** @type {number} */ (it.valor) / total) * Math.PI * 2;
    if (a1 - a >= Math.PI * 2 - 1e-6) a1 = a + Math.PI * 2 - 1e-4;
    els.push({ t: 'path', d: arco(cx, cy, R0, r0, a + 0.012, a1 - 0.012), f: PALETA[k % PALETA.length], s: null, sw: 0, o: 1 });
    a = a1;
  });
  els.push(T(cx, cy + 3, total ? usdMM(total, 1).replace(' mil M', '') : 'sin dato', { a: 'middle', sz: 19, w: 600 }));
  els.push(T(cx, cy + 19, 'US$ mil M', { a: 'middle', sz: 11, f: 'muted' }));
  els.push(T(cx, cy + R0 + 18, periodo, { a: 'middle', sz: 11, f: 'muted' }));
  items.forEach((it, k) => {
    const y = 34 + k * 40;
    const idx = validos.indexOf(it);
    els.push(R(196, y - 10, 10, 10, idx >= 0 ? PALETA[idx % PALETA.length] : 'gris', { rx: 5 }));
    els.push(T(214, y, it.etiqueta, { sz: 11.5, f: 'muted' }));
    els.push(T(214, y + 17, esNum(it.valor) && total ? `${pct(/** @type {number} */ (it.valor) / total)}  ·  ${usdMM(it.valor)}` : 'sin dato', { sz: 13, w: 600, f: esNum(it.valor) ? 'ink' : 'muted' }));
  });
  return { w: W, h: H, els, alt: `Dona: ${items.map((i) => `${i.etiqueta} ${esNum(i.valor) ? usdMM(i.valor) : 'sin dato'}`).join('; ')}` };
}
/** @param {number} cx @param {number} cy @param {number} R @param {number} r @param {number} a0 @param {number} a1 */
function arco(cx, cy, R, r, a0, a1) {
  const p = (/** @type {number} */ rad, /** @type {number} */ a) => [cx + rad * Math.sin(a), cy - rad * Math.cos(a)].map((n) => n.toFixed(2)).join(' ');
  const lg = a1 - a0 > Math.PI ? 1 : 0;
  return `M${p(R, a0)} A${R} ${R} 0 ${lg} 1 ${p(R, a1)} L${p(r, a1)} A${r} ${r} 0 ${lg} 0 ${p(r, a0)} Z`;
}

/** Barras horizontales. @param {{etiqueta:string, valor:number|null}[]} items @param {(v:number)=>string} fmt */
export function barrasH(items, fmt, color = 'teal') {
  const W = 480, fila = 32, H = items.length * fila + 12, x0 = 190, ancho = 220;
  const max = Math.max(1e-9, ...items.map((i) => (esNum(i.valor) ? Math.abs(i.valor) : 0)));
  const els = [];
  items.forEach((it, k) => {
    const y = 8 + k * fila;
    els.push(T(0, y + 15, it.etiqueta, { sz: 11.5, f: 'muted' }));
    els.push(R(x0, y + 4, ancho, 14, 'panel', { rx: 7 }));
    if (esNum(it.valor)) {
      const w = (Math.abs(it.valor) / max) * ancho;
      els.push(R(x0, y + 4, w, 14, color, { rx: 7, growX: true, k }));
      els.push(T(x0 + ancho + 8, y + 16, fmt(it.valor), { sz: 12, w: 600 }));
    } else els.push(T(x0 + ancho + 8, y + 16, 'sin dato', { sz: 11, f: 'muted' }));
  });
  return { w: W, h: H, els, alt: items.map((i) => `${i.etiqueta}: ${esNum(i.valor) ? fmt(i.valor) : 'sin dato'}`).join('; ') };
}

/** Barras verticales; las estimaciones llevan trama. @param {{etiqueta:string, valor:number|null, estimado?:boolean}[]} items @param {(v:number)=>string} fmt */
export function barrasV(items, fmt, color = 'teal', H = 200) {
  const W = 480, top = 24, base = H - 26, x0 = 8, x1 = W - 8;
  const max = Math.max(1e-9, ...items.map((i) => (esNum(i.valor) ? i.valor : 0)));
  const y = escala(0, max, base, top);
  const paso = (x1 - x0) / items.length, bw = Math.min(30, paso * 0.42);
  const els = [L(x0, base, x1, base, 'grid', { sw: 1 })];
  items.forEach((it, k) => {
    const cx = x0 + paso * (k + 0.5);
    if (esNum(it.valor)) {
      els.push(R(cx - bw / 2, y(it.valor), bw, base - y(it.valor), color, { hatch: !!it.estimado, rx: bw / 2, grow: true, k, o: it.estimado ? 0.55 : 1 }));
      els.push(T(cx, y(it.valor) - 7, fmt(it.valor), { a: 'middle', sz: 11, w: 600 }));
    } else els.push(T(cx, base - 6, 'sin dato', { a: 'middle', sz: 10, f: 'muted' }));
    els.push(etX(cx, base + 16, it.etiqueta, k, items.length));
  });
  if (items.some((i) => i.estimado)) els.push(...leyenda([{ etiqueta: 'Reportado', color }, { etiqueta: 'Estimado (e)', color, tipo: 'trama' }], W - 200, 11));
  return { w: W, h: H, els, alt: items.map((i) => `${i.etiqueta}: ${esNum(i.valor) ? fmt(i.valor) : 'sin dato'}`).join('; ') };
}

/** Ventas (barras) + FCF (curva), US$ mil M. @param {{periodo:string, ventas:number|null, fcf:number|null, estimado?:boolean}[]} anual */
export function ventasFcf(anual) {
  const W = 480, H = 250, top = 64, base = H - 26, x0 = 34, x1 = W - 6;
  const max = Math.max(1, ...anual.flatMap((a) => [a.ventas, a.fcf].filter(esNum)));
  const tk = ticks(0, max, 4);
  const y = escala(0, tk[tk.length - 1], base, top);
  const paso = (x1 - x0) / anual.length, bw = Math.min(26, paso * 0.4);
  const els = [...ejeY(tk, y, x0, x1, (v) => String(v))];
  /** @type {[number, number|null][]} */
  const pts = [];
  anual.forEach((a, k) => {
    const cx = x0 + paso * (k + 0.5);
    if (esNum(a.ventas)) els.push(R(cx - bw / 2, y(a.ventas), bw, base - y(a.ventas), 'lavanda', { hatch: !!a.estimado, rx: bw / 2, grow: true, k }));
    else els.push(T(cx, base - 6, 'sin dato', { a: 'middle', sz: 9.5, f: 'muted' }));
    els.push(etX(cx, base + 16, a.periodo, k, anual.length));
    pts.push([cx, esNum(a.fcf) ? y(a.fcf) : null]);
  });
  els.push(...curva(pts, 'coral'));
  const u = [...anual.keys()].reverse().find((k) => esNum(anual[k].fcf));
  const uv = [...anual.keys()].reverse().find((k) => esNum(anual[k].ventas));
  if (u !== undefined) {
    const mk = [{ y: /** @type {number} */ (pts[u][1]), c: 'coral', txt: `FCF ${anual[u].periodo}: ${usdMM(anual[u].fcf)}` }];
    if (uv === u) mk.unshift({ y: y(/** @type {number} */ (anual[u].ventas)), c: 'teal', txt: `Ventas: ${usdMM(anual[u].ventas)}` });
    els.push(...marcador(pts[u][0], top - 4, base, mk, W));
  }
  els.push(...leyenda([{ etiqueta: 'Ventas', color: 'lavanda' }, { etiqueta: 'FCF', color: 'coral', tipo: 'linea' }], x0, 12));
  return { w: W, h: H, els, alt: anual.map((a) => `${a.periodo}: ventas ${esNum(a.ventas) ? a.ventas : 'sin dato'}, FCF ${esNum(a.fcf) ? a.fcf : 'sin dato'}`).join('; ') };
}

/** P/U histórico empresa vs pares + mediana (calculada). @param {{periodo:string, empresa:number|null, pares:number|null}[]} serie @param {string} pares */
export function peLineas(serie, pares) {
  const W = 480, H = 260, top = 66, base = H - 26, x0 = 34, x1 = W - 10;
  const vals = serie.flatMap((s) => [s.empresa, s.pares]).filter(esNum);
  const tk = ticks(0, Math.max(10, ...vals), 4);
  const y = escala(0, tk[tk.length - 1], base, top);
  const x = escala(0, Math.max(1, serie.length - 1), x0 + 8, x1 - 8);
  const med = mediana(serie.map((s) => s.empresa));
  const els = [...ejeY(tk, y, x0, x1, (v) => `${v}x`)];
  serie.forEach((s, k) => els.push(etX(x(k), base + 16, s.periodo, k, serie.length)));
  if (esNum(med)) {
    els.push(L(x0, y(med), x1, y(med), 'muted', { dash: '2 3', o: 0.7 }));
    els.push(T(x0 + 4, y(med) - 6, `Mediana ${mult(med)} (cálculo)`, { sz: 10, f: 'muted' }));
  }
  els.push(...curva(serie.map((s, k) => [x(k), esNum(s.pares) ? y(s.pares) : null]), 'coral'));
  els.push(...curva(serie.map((s, k) => [x(k), esNum(s.empresa) ? y(s.empresa) : null]), 'teal'));
  const u = [...serie.keys()].reverse().find((k) => esNum(serie[k].empresa));
  if (u !== undefined) {
    const mk = [{ y: y(/** @type {number} */ (serie[u].empresa)), c: 'teal', txt: `Empresa ${serie[u].periodo}: ${mult(serie[u].empresa)}` }];
    if (esNum(serie[u].pares)) mk.push({ y: y(serie[u].pares), c: 'coral', txt: `${pares}: ${mult(serie[u].pares)}` });
    els.push(...marcador(x(u), top - 4, base, mk, W));
  }
  els.push(...leyenda([{ etiqueta: 'Empresa', color: 'teal', tipo: 'linea' }, { etiqueta: pares, color: 'coral', tipo: 'linea' }], x0, 12));
  return { w: W, h: H, els, alt: `P/U histórico; mediana de la empresa ${esNum(med) ? mult(med) : 'sin dato'}` };
}

/**
 * Precio 12 meses a todo el ancho con consenso, PO y zonas.
 * @param {{f:string,c:number|null}[]} serie
 * @param {{consenso:number|null, po:number|null, tramos:{tramo:string,desde:number|null,hasta:number|null}[]}} ref
 */
export function precioAncho(serie, ref) {
  const W = 720, H = 300, top = 52, base = H - 26, x0 = 40, x1 = W - 138;
  const vals = [...serie.map((p) => p.c), ref.consenso, ref.po, ...ref.tramos.flatMap((t) => [t.desde, t.hasta])].filter(esNum);
  const tk = ticks(Math.min(...vals) * 0.95, Math.max(...vals) * 1.03, 5);
  const y = escala(tk[0], tk[tk.length - 1], base, top);
  const x = escala(0, Math.max(1, serie.length - 1), x0, x1);
  const els = [...ejeY(tk, y, x0, x1, (v) => `${v}`)];
  ref.tramos.forEach((t) => {
    if (!esNum(t.desde) || !esNum(t.hasta)) return;
    els.push(R(x0, y(t.hasta), x1 - x0, y(t.desde) - y(t.hasta), 'turquesa', { o: 0.16 }));
    els.push(T(x1 - 6, (y(t.hasta) + y(t.desde)) / 2 + 4, `Tramo ${t.tramo} · ${usd(t.desde, 0)}–${usd(t.hasta, 0)}`, { a: 'end', sz: 10, f: 'teal', w: 500 }));
  });
  const marcas = serie.map((p, k) => [p, k]).filter(([p], i, arr) => i === 0 || /** @type {any} */ (p).f.slice(0, 7) !== /** @type {any} */ (arr[i - 1][0]).f.slice(0, 7));
  marcas.forEach(([p, k], i) => { if (i % 2 === 0) els.push(etX(x(/** @type {number} */ (k)), base + 16, fechaCorta(/** @type {any} */ (p).f), i, marcas.length)); });
  const etiquetas = [];
  if (esNum(ref.consenso)) { els.push(L(x0, y(ref.consenso), x1, y(ref.consenso), 'coral', { dash: '6 4', sw: 1.6 })); etiquetas.push([y(ref.consenso), `◆ Consenso ${usd(ref.consenso)}`, 'coral']); }
  if (esNum(ref.po)) { els.push(L(x0, y(ref.po), x1, y(ref.po), 'marino', { sw: 1.4, dash: '1 3' })); etiquetas.push([y(ref.po), `○ PO base ${usd(ref.po)}`, 'marino']); }
  const pp = /** @type {[number, number|null][]} */ (serie.map((p, k) => [x(k), esNum(p.c) ? y(p.c) : null]));
  els.push(...curva(pp, 'teal', { sw: 2, suave: false, glow: false }));
  const ult = [...serie.keys()].reverse().find((k) => esNum(serie[k].c));
  const imax = serie.reduce((m, p, k) => (esNum(p.c) && (!esNum(serie[m].c) || p.c > /** @type {number} */ (serie[m].c)) ? k : m), 0);
  if (esNum(serie[imax]?.c)) els.push(...marcador(x(imax), top - 4, base, [{ y: y(/** @type {number} */ (serie[imax].c)), c: 'teal', txt: `Máximo ${fecha(serie[imax].f)}: ${usd(serie[imax].c)}` }], W));
  if (ult !== undefined) { els.push({ t: 'circle', cx: x(ult), cy: y(/** @type {number} */ (serie[ult].c)), r: 5, f: 'bg', s: 'teal', sw: 2.2 }); etiquetas.push([y(/** @type {number} */ (serie[ult].c)), `● Hoy ${usd(serie[ult].c)}`, 'teal']); }
  separar(etiquetas, 15).forEach(([yy, t, c]) => els.push(T(x1 + 8, yy + 4, t, { sz: 11, w: 600, f: c })));
  return { w: W, h: H, els, alt: `Precio de cierre diario, 12 meses. ${etiquetas.map((e) => e[1]).join('; ')}` };
}

/** Evita que se encimen etiquetas laterales. @param {[number,string,string][]} et @param {number} gap */
function separar(et, gap) {
  const s = [...et].sort((a, b) => a[0] - b[0]);
  for (let i = 1; i < s.length; i++) if (s[i][0] - s[i - 1][0] < gap) s[i][0] = s[i - 1][0] + gap;
  return s;
}

/** Matriz probabilidad × impacto (1–5). @param {{n:number, p:number|null, i:number|null}[]} riesgos */
export function matriz(riesgos) {
  const W = 420, H = 300, x0 = 46, y0 = 12, lado = 46;
  const els = [];
  for (let p = 1; p <= 5; p++) for (let i = 1; i <= 5; i++) {
    const s = p * i;
    els.push(R(x0 + (p - 1) * lado, y0 + (5 - i) * lado, lado - 3, lado - 3, s >= 15 ? 'coral' : s >= 8 ? 'turquesa' : 'panel', { o: s >= 15 ? 0.2 : s >= 8 ? 0.22 : 1, rx: 8 }));
  }
  for (let k = 1; k <= 5; k++) {
    els.push(T(x0 + (k - 0.5) * lado, y0 + 5 * lado + 14, String(k), { a: 'middle', sz: 10, f: 'muted' }));
    els.push(T(x0 - 8, y0 + (5 - k + 0.5) * lado + 4, String(k), { a: 'end', sz: 10, f: 'muted' }));
  }
  els.push(T(x0 + 2.5 * lado, H - 6, 'Probabilidad →', { a: 'middle', sz: 10.5, f: 'muted' }));
  els.push(T(10, y0 + 8, 'Impacto ↑', { sz: 10.5, f: 'muted' }));
  /** @type {Record<string, number>} */
  const ocup = {};
  riesgos.forEach((r) => {
    if (!esNum(r.p) || !esNum(r.i)) return;
    const k = `${r.p}-${r.i}`, n = (ocup[k] = (ocup[k] ?? -1) + 1);
    const tot = riesgos.filter((q) => q.p === r.p && q.i === r.i).length;
    const off = tot === 1 ? [[0, 0]] : tot === 2 ? [[-11, 0], [11, 0]] : [[-11, -11], [11, -11], [-11, 11], [11, 11]];
    const [dx, dy] = off[Math.min(n, off.length - 1)];
    const cx = x0 + (r.p - 0.5) * lado - 1.5 + dx, cy = y0 + (5 - r.i + 0.5) * lado - 1.5 + dy;
    els.push({ t: 'circle', cx, cy, r: tot > 1 ? 9 : 10, f: r.p * r.i >= 15 ? 'coral' : r.p * r.i >= 8 ? 'teal' : 'verde', s: 'bg', sw: 1.5 });
    els.push(T(cx, cy + 4, String(r.n), { a: 'middle', sz: tot > 1 ? 10 : 11, w: 600, f: 'bg' }));
  });
  els.push(...leyenda([{ etiqueta: 'P×I ≥ 15', color: 'coral' }, { etiqueta: '8–14', color: 'turquesa' }, { etiqueta: '< 8', color: 'panel' }], x0 + 5 * lado + 12, 24).map((e, k) => ({ ...e, ...(e.t === 'rect' ? { x: x0 + 5 * lado + 14, y: 20 + Math.floor(k / 2) * 22 } : { x: x0 + 5 * lado + 30, y: 30 + Math.floor(k / 2) * 22 }) })));
  return { w: W, h: H, els, alt: riesgos.map((r) => `Riesgo ${r.n}: probabilidad ${r.p ?? 'sin dato'}, impacto ${r.i ?? 'sin dato'}`).join('; ') };
}

/** Escenarios: precio, probabilidad y retorno. @param {import('../types').Caso[]} casos @param {number|null} precio */
export function escenarios(casos, precio) {
  const W = 720, H = 250, top = 56, base = H - 44, x0 = 16, x1 = W - 16;
  const max = Math.max(1, ...casos.map((c) => c.precio).filter(esNum), esNum(precio) ? precio : 0);
  const y = escala(0, max, base, top);
  const col = { bajista: 'coral', base: 'teal', alcista: 'turquesa' };
  const paso = (x1 - x0) / casos.length, bw = 64;
  const els = [L(x0, base, x1, base, 'grid', { sw: 1 })];
  casos.forEach((c, k) => {
    const cx = x0 + paso * (k + 0.5);
    const nombre = c.caso[0].toUpperCase() + c.caso.slice(1);
    if (esNum(c.precio)) {
      els.push(R(cx - bw / 2, y(c.precio), bw, base - y(c.precio), col[c.caso] ?? 'gris', { hatch: c.caso === 'bajista', rx: 14, grow: true, k }));
      els.push(...pildora(cx, y(c.precio) - 50, `${esNum(c.prob) ? pct(c.prob).replace('.0%', '%') : 'sin dato'} prob.`, col[c.caso] ?? 'muted', W));
      els.push(T(cx, y(c.precio) - 12, `${usd(c.precio, 0)} · ${esNum(precio) ? pct(c.precio / precio - 1, true) : 'sin dato'}`, { a: 'middle', sz: 13, w: 600 }));
    }
    els.push(T(cx, base + 18, nombre, { a: 'middle', sz: 12, w: 600 }));
    els.push(T(cx, base + 33, `UPA ${esNum(c.upa) ? c.upa.toFixed(2) : 'sin dato'} × ${mult(c.multiplo, 0)}`, { a: 'middle', sz: 10.5, f: 'muted' }));
  });
  if (esNum(precio)) {
    els.push(L(x0, y(precio), x1, y(precio), 'marino', { dash: '1 3', sw: 1.4 }));
    els.push(T(x0, y(precio) - 6, `Precio hoy ${usd(precio)}`, { sz: 11, w: 600, f: 'marino' }));
  }
  return { w: W, h: H, els, alt: casos.map((c) => `${c.caso}: ${usd(c.precio, 0)}, probabilidad ${pct(c.prob)}`).join('; ') };
}

/** Precio + SMA50/200 + RSI14. @param {import('../types').PuntoTecnico[]} serie */
export function tecnico(serie) {
  const W = 720, H = 340, x0 = 40, x1 = W - 10, top = 56, base = 216, rTop = 244, rBase = H - 24;
  const vals = serie.flatMap((p) => [p.c, p.sma50, p.sma200]).filter(esNum);
  const tk = ticks(Math.min(...vals) * 0.97, Math.max(...vals) * 1.02, 4);
  const y = escala(tk[0], tk[tk.length - 1], base, top);
  const x = escala(0, Math.max(1, serie.length - 1), x0, x1);
  const yr = escala(0, 100, rBase, rTop);
  const els = [...ejeY(tk, y, x0, x1, (v) => `${v}`)];
  els.push(...curva(serie.map((p, k) => [x(k), esNum(p.sma200) ? y(p.sma200) : null]), 'marino', { sw: 1.4, dash: '1.5 3' }));
  els.push(...curva(serie.map((p, k) => [x(k), esNum(p.sma50) ? y(p.sma50) : null]), 'coral', { sw: 2 }));
  els.push(...curva(serie.map((p, k) => [x(k), esNum(p.c) ? y(p.c) : null]), 'teal', { sw: 1.8, suave: false, glow: false }));
  els.push(R(x0, yr(70), x1 - x0, yr(30) - yr(70), 'panel', { rx: 6 }));
  [30, 70].forEach((v) => { els.push(L(x0, yr(v), x1, yr(v), 'grid', { sw: 0.8, dash: '2 4' })); els.push(T(x0 - 6, yr(v) + 4, String(v), { a: 'end', sz: 10, f: 'muted' })); });
  els.push(...curva(serie.map((p, k) => [x(k), esNum(p.rsi) ? yr(p.rsi) : null]), 'teal', { sw: 1.4, glow: false, suave: false }));
  els.push(T(x0 + 6, rTop - 6, 'RSI 14', { sz: 10, f: 'muted', w: 600 }));
  const meses = [];
  serie.forEach((p, k) => { if (k === 0 || p.f.slice(0, 7) !== serie[k - 1].f.slice(0, 7)) meses.push([k, p.f]); });
  meses.forEach(([k, f], i) => els.push(etX(x(/** @type {number} */ (k)), H - 6, fechaCorta(/** @type {string} */ (f)), i, meses.length)));
  const u = serie.length - 1, pu = serie[u];
  if (pu) {
    const mk = [];
    if (esNum(pu.sma50)) mk.push({ y: y(pu.sma50), c: 'coral', txt: `SMA50: ${usd(pu.sma50)}` });
    if (esNum(pu.c)) mk.push({ y: y(pu.c), c: 'teal', txt: `Cierre: ${usd(pu.c)}` });
    if (mk.length) els.push(...marcador(x(u) - 2, top - 4, base, mk, W));
  }
  els.push(...leyenda([{ etiqueta: 'Cierre', color: 'teal', tipo: 'linea' }, { etiqueta: 'SMA50', color: 'coral', tipo: 'linea' }, { etiqueta: 'SMA200', color: 'marino', tipo: 'puntos' }], x0, 12));
  return { w: W, h: H, els, alt: `Precio con SMA50 y SMA200, ${serie.length} sesiones, y RSI de 14 días` };
}

/**
 * Franjas de tramos A/B/C con líneas de precio de hoy, PO base, bajista y alcista.
 * @param {{tramo:string,desde:number|null,hasta:number|null}[]} tramos
 * @param {{hoy:number|null, po:number|null, bajista:number|null, alcista:number|null}} l
 */
export function zonas(tramos, l) {
  const W = 480, H = 260, x0 = 40, x1 = W - 120, top = 12, base = H - 12;
  const vals = [...tramos.flatMap((t) => [t.desde, t.hasta]), l.hoy, l.po, l.bajista, l.alcista].filter(esNum);
  const tk = ticks(Math.min(...vals) * 0.9, Math.max(...vals) * 1.05, 5);
  const y = escala(tk[0], tk[tk.length - 1], base, top);
  const els = [...ejeY(tk, y, x0, x1, (v) => `${v}`)];
  const op = { A: 0.3, B: 0.2, C: 0.12 };
  tramos.forEach((t) => {
    if (!esNum(t.desde) || !esNum(t.hasta)) return;
    els.push(R(x0, y(t.hasta), x1 - x0, y(t.desde) - y(t.hasta), 'teal', { o: op[/** @type {'A'|'B'|'C'} */ (t.tramo)] ?? 0.1, rx: 6, growX: true }));
    els.push(T(x0 + 8, (y(t.hasta) + y(t.desde)) / 2 + 4, `Tramo ${t.tramo} · ${usd(t.desde, 0)}–${usd(t.hasta, 0)}`, { sz: 10.5, w: 600, f: 'teal' }));
  });
  /** @type {[number,string,string][]} */
  const et = [];
  /** @type {[number|null, string, string, string|undefined][]} */
  const lineas = [[l.alcista, 'Alcista', 'turquesa', '2 3'], [l.po, 'PO base', 'marino', undefined], [l.hoy, 'Hoy', 'teal', undefined], [l.bajista, 'Bajista', 'coral', '2 3']];
  lineas.forEach(([v, n, c, d]) => { if (esNum(v)) { els.push(L(x0, y(v), x1, y(v), c, { sw: 1.8, dash: d })); et.push([y(v), `${n} ${usd(v, 0)}`, c]); } });
  separar(et, 15).forEach(([yy, t, c]) => els.push(T(x1 + 8, yy + 4, t, { sz: 11, w: 600, f: c })));
  return { w: W, h: H, els, alt: `Zonas de entrada; ${et.map((e) => e[1]).join('; ')}` };
}

/**
 * Medidor semicircular: rango bajista→alcista con marcas de hoy y PO.
 * @param {{bajista:number|null, alcista:number|null, hoy:number|null, po:number|null}} v
 */
export function medidor(v) {
  const W = 280, H = 170, cx = 140, cy = 140, R0 = 112, r0 = 92;
  const els = [];
  if (!esNum(v.bajista) || !esNum(v.alcista) || v.alcista <= v.bajista) return { w: W, h: H, els: [T(cx, cy - 40, 'sin dato', { a: 'middle', f: 'muted' })], alt: 'Medidor sin dato' };
  const a = (/** @type {number} */ val) => -Math.PI / 2 + Math.max(0, Math.min(1, (val - /** @type {number} */ (v.bajista)) / (/** @type {number} */ (v.alcista) - /** @type {number} */ (v.bajista)))) * Math.PI;
  els.push({ t: 'path', d: arco(cx, cy, R0, r0, -Math.PI / 2, Math.PI / 2), f: 'panel', s: null, sw: 0 });
  if (esNum(v.hoy)) els.push({ t: 'path', d: arco(cx, cy, R0, r0, -Math.PI / 2, a(v.hoy)), f: 'teal', s: null, sw: 0 });
  if (esNum(v.po)) {
    const ap = a(v.po), p1 = [cx + (r0 - 6) * Math.sin(ap), cy - (r0 - 6) * Math.cos(ap)], p2 = [cx + (R0 + 6) * Math.sin(ap), cy - (R0 + 6) * Math.cos(ap)];
    els.push(L(p1[0], p1[1], p2[0], p2[1], 'coral', { sw: 3 }));
    els.push(T(p2[0] + 4, p2[1] - 2, `PO ${usd(v.po, 0)}`, { sz: 10.5, w: 600, f: 'coral' }));
  }
  if (esNum(v.hoy)) {
    const ah = a(v.hoy);
    els.push(L(cx, cy, cx + (r0 - 14) * Math.sin(ah), cy - (r0 - 14) * Math.cos(ah), 'marino', { sw: 3 }));
    els.push({ t: 'circle', cx, cy, r: 8, f: 'bg', s: 'marino', sw: 3 });
  }
  els.push(T(cx - R0, cy + 18, `Bajista ${usd(v.bajista, 0)}`, { sz: 10, f: 'muted' }));
  els.push(T(cx + R0, cy + 18, `Alcista ${usd(v.alcista, 0)}`, { a: 'end', sz: 10, f: 'muted' }));
  return { w: W, h: H + 10, els, alt: `Precio de hoy ${usd(v.hoy)} dentro del rango bajista ${usd(v.bajista, 0)} a alcista ${usd(v.alcista, 0)}; PO ${usd(v.po, 0)}` };
}

/**
 * Arte ASCII de una serie (área rellena con caracteres de densidad decreciente).
 * Devuelve texto plano para un <pre>; los null quedan como columnas vacías.
 * @param {(number|null)[]} valores @param {number} cols @param {number} filas
 */
export function ascii(valores, cols = 96, filas = 26) {
  const v = valores.filter(esNum);
  if (!v.length) return '';
  const min = Math.min(...v), max = Math.max(...v);
  const lo = min - (max - min) * 0.35;
  const alturas = Array.from({ length: cols }, (_, c) => {
    const val = valores[Math.round((c / (cols - 1)) * (valores.length - 1))];
    return esNum(val) ? Math.round(((val - lo) / (max - lo || 1)) * (filas - 1)) : -1;
  });
  const borde = 'YYVV7';
  const cuerpo = '#Y{[(|!;:,.';
  const lineas = [];
  for (let f = filas - 1; f >= 0; f--) {
    let l = '';
    for (let c = 0; c < cols; c++) {
      const h = alturas[c];
      if (h < 0 || f > h) { l += ' '; continue; }
      const d = h - f;
      if (d === 0) l += borde[(c * 7 + f) % borde.length];
      else {
        const i = Math.min(cuerpo.length - 1, Math.floor((d / Math.max(1, h)) * cuerpo.length + ((c * 13 + f * 7) % 3) * 0.4));
        l += (c + f) % 2 && i > 6 ? ' ' : cuerpo[i];
      }
    }
    lineas.push(l.replace(/\s+$/, ''));
  }
  return lineas.join('\n');
}
