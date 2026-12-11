// Modelo de vista: convierte report.json en páginas → bloques → piezas ya formateadas.
// Lo consumen tanto la app React como el prototipo de diseño; aquí vive toda cifra calculada.
import { PAGINAS } from './blocks.js';
import { parseMarkdown } from './markdown.js';
import { esNum, formatear, usd, usdM, usdMM, pct, mult, num, SIN_DATO } from './format.js';
import { esperado, verificarAritmetica } from './arith.js';
import * as G from './charts.js';

/** @param {import('../types').Report} report */
export function construirPaginas(report) {
  const d = report.data;
  const aritmetica = verificarAritmetica(d);
  return PAGINAS.map((p) => ({
    n: p.n, id: p.id, titulo: p.titulo, corto: p.corto,
    bloques: p.bloques.map(([b, tituloDef, visual, ancho]) => {
      const clave = `${p.n}.${b}`;
      const bl = report.blocks?.[clave];
      const estado = !bl ? 'falta' : bl.estado === 'n/a' ? 'n/a' : 'ok';
      const piezas = estado === 'ok' ? piezasDe(clave, visual, d, aritmetica) : [];
      return marcar({
        clave,
        titulo: bl?.titulo || tituloDef,
        estado,
        esOk: estado === 'ok', esNa: estado === 'n/a', esFalta: estado === 'falta',
        motivo: bl?.motivo ?? (estado === 'n/a' ? 'sin motivo declarado' : null),
        md: estado === 'ok' ? parseMarkdown(bl?.texto ?? '') : [],
        ancho,
        estilo: estiloDe(b),
        piezas,
      });
    }),
  }));
}

/** @param {string} b */
function estiloDe(b) {
  return ({ titular: 'titular', accion_sugerida: 'accion', decision: 'decision', declaraciones_finales: 'legal', callout_po: 'callout' })[b] ?? 'normal';
}

/** Agrega banderas booleanas para plantillas sin expresiones. @param {any} b */
function marcar(b) {
  b.piezas = b.piezas.map((/** @type {any} */ p) => ({ ...p, esKpis: p.tipo === 'kpis', esTabla: p.tipo === 'tabla', esGrafica: p.tipo === 'grafica', esFormula: p.tipo === 'formula', esBandera: p.tipo === 'bandera', esNota: p.tipo === 'nota' }));
  b.completo = b.ancho === 'c';
  return b;
}

/** @param {string|number|null|undefined} v @param {any} [f] @returns {import('../types').Celda} */
const celda = (v, f = 'texto', extra = {}) => {
  const t = formatear(v, f);
  return { t, num: typeof v === 'number', sinDato: t === SIN_DATO, ...extra };
};
/** @param {number|null|undefined} v */
const tonoRet = (v) => (esNum(v) ? (v >= 0 ? 'pos' : 'neg') : undefined);

/** @param {import('../types').Tabla|undefined} t */
function tablaDe(t) {
  if (!t) return null;
  return {
    tipo: 'tabla', columnas: t.columnas, origen: t.origen, fuente: t.fuente, fecha: t.fecha, nota: t.nota,
    filas: t.filas.map((f) => f.map((v, i) => celda(v, t.formatos?.[i] ?? 'texto'))),
  };
}

/**
 * @param {string} clave @param {string|null} visual @param {import('../types').ReportData} d
 * @param {import('../types').Comprobacion[]} ar
 */
function piezasDe(clave, visual, d, ar) {
  const out = [];
  const m = d.market, s = d.scenarios, f = d.financials;
  const precio = m?.precio;
  const fin = { fuente: f?.fuente, fecha: f?.fecha };
  switch (visual) {
    case 'kpis': {
      const c = Object.fromEntries(ar.map((x) => [x.id, x]));
      out.push({ tipo: 'kpis', items: [
        kpi('PO 12m (base propio)', usd(s?.po, 0), 'estimacion', c.po),
        kpi('Potencial', pct(s?.potencial, true), 'calculo', c.potencial),
        kpi('Capitalización', usdMM(esNum(m?.capitalizacion_m) ? m.capitalizacion_m / 1000 : null), 'mercado', c.cap),
        kpi(`Precio (cierre ${m?.fecha_precio?.slice(5) ?? ''})`, usd(precio), 'mercado'),
      ] });
      break;
    }
    case 'dona':
      out.push(graf('Ventas por segmento', 'US$ miles de millones', 'declarado', fin, G.dona(f.mezcla, f.mezcla_periodo)));
      break;
    case 'ventas_anuales': {
      const items = f.anual.map((a, k) => {
        const prev = f.anual[k - 1]?.ventas;
        return { etiqueta: a.periodo, valor: esNum(a.ventas) && esNum(prev) ? a.ventas / prev - 1 : null, estimado: a.estimado };
      }).slice(1);
      out.push(graf('Crecimiento anual de ventas', '% a/a (cálculo sobre ventas declaradas y estimadas)', 'calculo', fin, G.barrasV(items, (v) => pct(v), 'teal', 190)));
      break;
    }
    case 'crec_segmento':
      out.push(graf('Crecimiento a/a por segmento', '% a/a', 'declarado', fin, G.barrasH(f.crecimiento, (v) => pct(v), 'azul')));
      break;
    case 'ventas_fcf':
      out.push(graf('Ventas (barras) y FCF (línea)', 'US$ miles de millones', 'declarado', fin, G.ventasFcf(f.anual)));
      break;
    case 'fcf_acum':
      out.push(graf('FCF acumulado como % de la capitalización actual', '% de la capitalización', 'calculo', fin,
        G.barrasV(f.fcf_acumulado.map((x) => ({ etiqueta: x.periodo, valor: x.pct })), (v) => pct(v), 'turquesa', 190)));
      break;
    case 'formula_po': {
      const c = ar.find((x) => x.id === 'po');
      out.push({ tipo: 'formula', estado: c?.estado ?? 'sin_dato', esOk: c?.estado === 'ok', esDisc: c?.estado === 'discrepancia',
        partes: [
          { etiqueta: 'UPA base', valor: usd(s.upa_base), origen: 'estimacion' },
          { etiqueta: 'Múltiplo', valor: mult(s.multiplo_base, 0), origen: 'estimacion' },
        ],
        resultado: usd(s.po, 0),
        calculado: esNum(c?.calculado) ? usd(c.calculado) : SIN_DATO,
        potencial: pct(s.potencial, true),
        precio: usd(precio),
      });
      break;
    }
    case 'pe_lineas':
      out.push(graf('P/U al cierre de cada ejercicio', 'veces (x)', 'calculo', { fuente: d.history.fuente, fecha: d.history.fecha }, G.peLineas(d.history.pe_series, d.history.nombre_pares)));
      break;
    case 'sensibilidad': {
      const { upas, multiplos } = s.sensibilidad;
      out.push({ tipo: 'tabla', origen: 'calculo', fuente: 'UPA × múltiplo (cálculo en el navegador)', fecha: d.scenarios.fecha,
        columnas: ['Múltiplo / UPA', ...upas.map((u) => `${u.etiqueta} · ${esNum(u.valor) ? u.valor.toFixed(2) : SIN_DATO}`)],
        filas: multiplos.map((mu) => [
          { t: mult(mu, 0), cab: true },
          ...upas.map((u) => {
            const hl = u.valor === s.upa_base && mu === s.multiplo_base;
            return celda(esNum(u.valor) ? u.valor * mu : null, 'usd0', { hl });
          }),
        ]),
        nota: `Caso base resaltado: ${usd(s.upa_base)} × ${mult(s.multiplo_base, 0)}. Ilustraciones aritméticas, no pronósticos.`,
      });
      break;
    }
    case 'val_inversa': {
      const rets = [0, 0.15, 0.3];
      const caso = (n) => s.casos.find((c) => c.caso === n)?.upa ?? null;
      out.push({ tipo: 'tabla', origen: 'calculo', fuente: 'UPA requerida = precio × (1 + retorno) ÷ múltiplo', fecha: m.fecha_precio,
        columnas: ['Múltiplo de salida', 'UPA para 0%', 'UPA para +15%', 'UPA para +30%', `Bajista ${num(caso('bajista'), 2)}`, `Base ${num(caso('base'), 2)}`, `Alcista ${num(caso('alcista'), 2)}`],
        filas: s.multiplos_inversa.map((mu) => {
          const req = rets.map((r) => (esNum(precio) ? (precio * (1 + r)) / mu : null));
          const cubre = (/** @type {number|null} */ u) => (esNum(u) && esNum(req[1]) ? (u >= req[1] ? { t: '✓ cubre', tono: 'pos' } : { t: '✗ no cubre', tono: 'neg' }) : { t: SIN_DATO, sinDato: true });
          return [{ t: mult(mu, 0), cab: true }, ...req.map((v) => celda(v, 'num2')), cubre(caso('bajista')), cubre(caso('base')), cubre(caso('alcista'))];
        }),
        nota: '«Cubre» compara la UPA de cada escenario contra la requerida para +15%.',
      });
      break;
    }
    case 'retorno_precio': {
      const e = esperado(s.casos).precio;
      const cas = Object.fromEntries(s.casos.map((c) => [c.caso, c.precio]));
      const precios = [{ n: 'Hoy', p: precio }, ...d.entry.tramos.map((t) => ({ n: `Tramo ${t.tramo} (máx.)`, p: t.hasta }))];
      const r = (/** @type {number|null|undefined} */ obj, /** @type {number|null|undefined} */ p) => (esNum(obj) && esNum(p) ? obj / p - 1 : null);
      out.push({ tipo: 'tabla', origen: 'calculo', fuente: 'Escenarios y tramos del motor', fecha: s.fecha,
        columnas: ['Precio de entrada', 'US$', 'A PO base', 'Esperado', 'Bajista', 'Alcista', 'P/U base', 'Distancia a hoy'],
        filas: precios.map(({ n, p }) => [
          { t: n, cab: true }, celda(p, 'usd'),
          celda(r(s.po, p), 'pct_signo', { tono: tonoRet(r(s.po, p)) }),
          celda(r(e, p), 'pct_signo', { tono: tonoRet(r(e, p)) }),
          celda(r(cas.bajista, p), 'pct_signo', { tono: tonoRet(r(cas.bajista, p)) }),
          celda(r(cas.alcista, p), 'pct_signo', { tono: tonoRet(r(cas.alcista, p)) }),
          celda(esNum(p) && esNum(s.upa_base) ? p / s.upa_base : null, 'x'),
          celda(r(p, precio), 'pct_signo'),
        ]),
        nota: `Precio esperado ponderado ${usd(e)} (probabilidades de juicio propio, no calibradas).`,
      });
      break;
    }
    case 'ficha':
      out.push({ tipo: 'tabla', origen: 'mercado', fuente: m.fuente, fecha: m.fecha,
        columnas: ['Dato', 'Valor'],
        filas: [
          [{ t: `Precio (cierre ${m.fecha_precio})` }, celda(m.precio, 'usd')],
          [{ t: 'Acciones (m)' }, celda(m.acciones_m, 'num')],
          [{ t: 'Capitalización' }, celda(m.capitalizacion_m, 'usd_m')],
          [{ t: 'Deuda neta (− = caja neta)' }, celda(m.deuda_neta_m, 'usd_m')],
          [{ t: 'Valor empresa (cálculo)' }, celda(esNum(m.capitalizacion_m) && esNum(m.deuda_neta_m) ? m.capitalizacion_m + m.deuda_neta_m : null, 'usd_m')],
          [{ t: 'Beta 2 años' }, celda(m.beta, 'num2')],
          [{ t: 'Volumen prom. 3M (m)' }, celda(m.volumen_m, 'num1')],
          [{ t: 'Rango 52 semanas' }, { t: `${usd(m.min52)} – ${usd(m.max52)}` }],
          [{ t: 'Caída desde máximo 52s (cálculo)' }, celda(esNum(precio) && esNum(m.max52) ? precio / m.max52 - 1 : null, 'pct_signo')],
        ] });
      break;
    case 'consenso': {
      const c = m.consenso;
      out.push({ tipo: 'kpis', items: [
        kpi('Analistas', num(c.analistas), 'consenso'),
        kpi('Objetivo promedio', usd(c.objetivo_promedio), 'consenso'),
        kpi('Potencial al promedio', pct(esNum(c.objetivo_promedio) && esNum(precio) ? c.objetivo_promedio / precio - 1 : null, true), 'calculo'),
        kpi('Mediana · rango', `${usd(c.mediana, 0)} · ${usd(c.minimo, 0)}–${usd(c.maximo, 0)}`, 'consenso'),
      ] });
      break;
    }
    case 'recomendaciones':
      out.push(graf('Distribución de recomendaciones', 'número de analistas', 'consenso', { fuente: m.consenso.fuente, fecha: m.consenso.fecha },
        G.barrasH(m.consenso.distribucion.map((x) => ({ etiqueta: x.etiqueta, valor: x.n })), (v) => `${v}`, 'azul')));
      break;
    case 'precio_ancho':
      out.push(graf('Precio de la acción, consenso y PO — 12 meses', 'US$ por acción, cierres diarios', 'mercado', { fuente: m.fuente, fecha: m.fecha },
        G.precioAncho(m.serie, { consenso: m.consenso.objetivo_promedio, po: s.po, tramos: d.entry.tramos })));
      break;
    case 'bandera': {
      const B = { mejorando: ['▲', 'Mejorando'], estable: ['●', 'Estable'], deteriorando: ['▼', 'Deteriorando'] };
      const [glifo, etiqueta] = B[f.bandera] ?? ['·', SIN_DATO];
      out.push({ tipo: 'bandera', valor: f.bandera, etiqueta, glifo, esMejorando: f.bandera === 'mejorando', esEstable: f.bandera === 'estable', esDeteriorando: f.bandera === 'deteriorando' });
      break;
    }
    case 'trimestrales':
      out.push(graf('Ingresos trimestrales', 'US$ miles de millones', 'declarado', fin,
        G.barrasV(f.trimestral.map((q) => ({ etiqueta: q.periodo, valor: q.ventas, estimado: q.estimado })), (v) => v.toFixed(1), 'azul', 200)));
      break;
    case 'riesgos_tabla':
      out.push({ tipo: 'tabla', origen: 'estimacion', fuente: s.fuente, fecha: s.fecha,
        columnas: ['#', 'Riesgo', 'P', 'I', 'P×I', 'Señal / umbral'],
        filas: s.riesgos.map((r) => [{ t: String(r.n) }, { t: r.riesgo }, celda(r.p, 'num'), celda(r.i, 'num'), celda(esNum(r.p) && esNum(r.i) ? r.p * r.i : null, 'num', { hl: esNum(r.p) && esNum(r.i) && r.p * r.i >= 15 }), { t: r.senal }]),
        nota: 'P e I de 1 a 5, juicio propio. P×I calculado en el navegador.' });
      break;
    case 'matriz':
      out.push(graf('Matriz probabilidad × impacto', 'escala 1–5', 'estimacion', { fuente: s.fuente, fecha: s.fecha }, G.matriz(s.riesgos)));
      break;
    case 'escenarios_tabla': {
      const e = esperado(s.casos);
      out.push({ tipo: 'tabla', origen: 'estimacion', fuente: s.fuente, fecha: s.fecha,
        columnas: ['Caso', 'Prob.', 'Ventas e', 'UPA e', 'P/U', 'Precio', 'UPA × P/U', 'Retorno', 'Supuestos'],
        filas: [
          ...s.casos.map((c) => {
            const calc = esNum(c.upa) && esNum(c.multiplo) ? c.upa * c.multiplo : null;
            const disc = esNum(calc) && esNum(c.precio) && Math.abs(calc - c.precio) / calc > 0.01;
            const ret = esNum(c.precio) && esNum(precio) ? c.precio / precio - 1 : null;
            return [{ t: c.caso[0].toUpperCase() + c.caso.slice(1), cab: true }, celda(c.prob, 'pct'), celda(c.ventas_mm, 'usd_mm'), celda(c.upa, 'num2'), celda(c.multiplo, 'x'), celda(c.precio, 'usd0'),
              celda(calc, 'usd', disc ? { tono: 'neg', t: `${usd(calc)} ≠` } : {}), celda(ret, 'pct_signo', { tono: tonoRet(ret) }), { t: c.supuestos }];
          }),
          [{ t: 'Ponderado', cab: true }, { t: e.sumaOk ? '100%' : `${pct(e.sumaProb)} ≠ 100%`, tono: e.sumaOk ? undefined : 'neg' }, { t: '' }, { t: '' }, { t: '' }, celda(e.precio, 'usd'), { t: '' },
            celda(esNum(e.precio) && esNum(precio) ? e.precio / precio - 1 : null, 'pct_signo'), { t: 'Probabilidades de juicio propio, no calibradas' }],
        ],
        nota: `Horizonte: ${s.horizonte}. Precio = UPA × P/U; si no coincide con el declarado se marca «≠».` });
      break;
    }
    case 'escenarios':
      out.push(graf('Precio · probabilidad · retorno por escenario', 'US$ por acción', 'estimacion', { fuente: s.fuente, fecha: s.fecha }, G.escenarios(s.casos, precio)));
      break;
    case 'score': {
      const sc = d.score;
      const total = sc.filas.reduce((a, r) => a + (esNum(r.puntos) ? r.puntos : 0), 0);
      const max = sc.filas.reduce((a, r) => a + r.max, 0);
      out.push({ tipo: 'tabla', origen: 'calculo', fuente: sc.fuente, fecha: sc.fecha,
        columnas: ['Bloque', 'Criterio', 'Evidencia', 'Puntos'],
        filas: [...sc.filas.map((r) => [{ t: r.bloque }, { t: r.criterio }, { t: r.evidencia }, { t: `${esNum(r.puntos) ? r.puntos : 0}/${r.max}`, num: true, sinDato: !esNum(r.puntos) }]),
          [{ t: 'Total', cab: true }, { t: '' }, { t: 'Sin dato = 0 puntos. Ordena evidencia; no es una probabilidad.' }, { t: `${total}/${max}`, num: true, hl: true }]] });
      break;
    }
    case 'tecnico': {
      const t = d.technical;
      out.push({ tipo: 'kpis', items: [
        kpi('Precio', usd(precio), 'mercado'),
        kpi('SMA50', `${usd(t.sma50)} · ${pct(esNum(precio) && esNum(t.sma50) ? precio / t.sma50 - 1 : null, true)}`, 'calculo'),
        kpi('SMA200', `${usd(t.sma200)} · ${pct(esNum(precio) && esNum(t.sma200) ? precio / t.sma200 - 1 : null, true)}`, 'calculo'),
        kpi('RSI 14 (Wilder)', num(t.rsi14, 1), 'calculo'),
      ] });
      out.push(graf('Precio con SMA50 y SMA200; RSI 14', 'US$ por acción', 'mercado', { fuente: t.fuente, fecha: t.fecha }, G.tecnico(t.serie)));
      break;
    }
    case 'mapa_entrada': {
      const e = esperado(s.casos).precio;
      out.push({ tipo: 'tabla', origen: 'estimacion', fuente: d.entry.fuente, fecha: d.entry.fecha,
        columnas: ['Tramo', 'Rango', 'A PO base*', 'Esperado*', '% cuenta', 'Condición'],
        filas: d.entry.tramos.map((t) => [{ t: t.tramo, cab: true }, { t: `${usd(t.desde, 0)}–${usd(t.hasta, 0)}` },
          celda(esNum(s.po) && esNum(t.hasta) ? s.po / t.hasta - 1 : null, 'pct_signo'),
          celda(esNum(e) && esNum(t.hasta) ? e / t.hasta - 1 : null, 'pct_signo'),
          celda(t.pct_cuenta, 'pct'), { t: t.condicion }]),
        nota: '*Calculado desde el máximo de cada tramo. Zonas hipotéticas, no ejecutadas.' });
      break;
    }
    case 'zonas': {
      const cas = Object.fromEntries(s.casos.map((c) => [c.caso, c.precio]));
      out.push(graf('Tramos A/B/C frente a escenarios', 'US$ por acción', 'estimacion', { fuente: d.entry.fuente, fecha: d.entry.fecha },
        G.zonas(d.entry.tramos, { hoy: precio, po: s.po, bajista: cas.bajista ?? null, alcista: cas.alcista ?? null })));
      break;
    }
    case 'posicion': {
      const p = d.portfolio;
      const suma = d.entry.tramos.reduce((a, t) => a + (esNum(t.pct_cuenta) ? t.pct_cuenta : 0), 0);
      const cuadra = esNum(p.posicion_maxima_pct) && Math.abs(suma - p.posicion_maxima_pct) < 1e-9;
      out.push({ tipo: 'kpis', items: [
        kpi('Posición máxima', pct(p.posicion_maxima_pct), 'estimacion'),
        kpi('Suma de tramos A+B+C', `${pct(suma)} ${cuadra ? '✓' : '≠ máximo'}`, 'calculo'),
        kpi('Acciones individuales', `${num(p.acciones_actuales)} de ${p.max_acciones}`, 'declarado'),
      ] });
      break;
    }
    case 'tabla':
    default: break;
  }
  const t = tablaDe(d.tablas?.[clave]);
  if (t) out.push(t);
  return out;
}

/** @param {string} etiqueta @param {string} valor @param {string} origen @param {import('../types').Comprobacion} [c] */
function kpi(etiqueta, valor, origen, c) {
  return { etiqueta, valor, origen, sinDato: valor === SIN_DATO, disc: c?.estado === 'discrepancia' };
}
/** @param {string} titulo @param {string} unidad @param {string} origen @param {{fuente?:string, fecha?:string}} pf @param {any} escena */
function graf(titulo, unidad, origen, pf, escena) {
  return { tipo: 'grafica', titulo, unidad, origen, fuente: pf.fuente ?? SIN_DATO, fecha: pf.fecha ?? '', escena };
}

export { usdM };
