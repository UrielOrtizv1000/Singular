// Formatos es-MX del reporte: «Mes DD, AAAA», US$ con coma de miles y punto decimal,
// porcentajes con un decimal, múltiplos con «x». Un null nunca se rellena: «sin dato».

export const SIN_DATO = 'sin dato';
const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
const MESES_CORTOS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];

/** @param {unknown} v @returns {v is number} */
export const esNum = (v) => typeof v === 'number' && Number.isFinite(v);

/** @param {number} n @param {number} dec */
const miles = (n, dec) => n.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
/** @param {number} n */
const signo = (n) => (n < 0 ? '−' : '');

/** @param {string|null|undefined} iso */
export function fecha(iso) {
  if (!iso || typeof iso !== 'string') return SIN_DATO;
  const [y, m, d] = iso.slice(0, 10).split('-').map(Number);
  if (!y || !m || !d || m > 12) return SIN_DATO;
  return `${MESES[m - 1]} ${String(d).padStart(2, '0')}, ${y}`;
}
/** @param {string} iso */
export function fechaCorta(iso) {
  const [y, m] = iso.slice(0, 10).split('-').map(Number);
  return `${MESES_CORTOS[m - 1]} ${String(y).slice(2)}`;
}
/** @param {number|null|undefined} v */
export const usd = (v, dec = 2) => (esNum(v) ? `${signo(v)}US$${miles(Math.abs(v), dec)}` : SIN_DATO);
/** Millones de dólares. @param {number|null|undefined} v */
export const usdM = (v, dec = 0) => (esNum(v) ? `${signo(v)}US$${miles(Math.abs(v), dec)} m` : SIN_DATO);
/** Miles de millones de dólares. @param {number|null|undefined} v */
export const usdMM = (v, dec = 1) => (esNum(v) ? `${signo(v)}US$${miles(Math.abs(v), dec)} mil M` : SIN_DATO);
/** Fracción → porcentaje con un decimal (0.318 → 31.8%). @param {number|null|undefined} v */
export function pct(v, conSigno = false) {
  if (!esNum(v)) return SIN_DATO;
  const s = miles(Math.abs(v * 100), 1);
  if (v < 0) return `−${s}%`;
  return `${conSigno && v > 0 ? '+' : ''}${s}%`;
}
/** @param {number|null|undefined} v */
export const mult = (v, dec = 1) => (esNum(v) ? `${signo(v)}${miles(Math.abs(v), dec)}x` : SIN_DATO);
/** @param {number|null|undefined} v */
export const num = (v, dec = 0) => (esNum(v) ? `${signo(v)}${miles(Math.abs(v), dec)}` : SIN_DATO);

/**
 * @param {unknown} v
 * @param {import('../types').Formato} [formato]
 */
export function formatear(v, formato = 'texto') {
  if (v === null || v === undefined || v === '') return SIN_DATO;
  if (typeof v === 'string') return formato === 'fecha' ? fecha(v) : v;
  if (!esNum(v)) return SIN_DATO;
  switch (formato) {
    case 'usd': return usd(v);
    case 'usd0': return usd(v, 0);
    case 'usd_m': return usdM(v);
    case 'usd_mm': return usdMM(v);
    case 'pct': return pct(v);
    case 'pct_signo': return pct(v, true);
    case 'x': return mult(v);
    case 'num1': return num(v, 1);
    case 'num2': return num(v, 2);
    case 'num': return num(v);
    default: return String(v);
  }
}

export const ORIGENES = {
  declarado: { etiqueta: 'Declarado', glifo: '■' },
  guia: { etiqueta: 'Guía de la empresa', glifo: '▲' },
  consenso: { etiqueta: 'Consenso', glifo: '◆' },
  estimacion: { etiqueta: 'Estimación propia', glifo: '○' },
  calculo: { etiqueta: 'Cálculo', glifo: '=' },
  mercado: { etiqueta: 'Mercado', glifo: '●' },
};
/** @param {string|undefined} o */
export const origen = (o) => ORIGENES[/** @type {keyof typeof ORIGENES} */ (o)] ?? { etiqueta: o ?? SIN_DATO, glifo: '·' };

export const MODOS = { comprar: 'Comprar', esperar: 'Esperar', mantener: 'Mantener', actualizar: 'Actualizar' };
