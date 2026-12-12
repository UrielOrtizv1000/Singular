// Contrato del reporte (`reports/<TICKER>_<AAAA-MM-DD>/report.json`).
// Cifras: solo en `data`. Texto editorial: solo en `blocks`. Porcentajes como fracción (0.318 = 31.8 %).

export type Num = number | null;
export type Formato = 'texto' | 'usd' | 'usd0' | 'usd_m' | 'usd_mm' | 'pct' | 'pct_signo' | 'x' | 'num' | 'num1' | 'num2' | 'fecha';
/** declarado (filing) · guia (de la empresa) · consenso · estimacion (propia) · calculo · mercado (precio, volumen) */
export type Origen = 'declarado' | 'guia' | 'consenso' | 'estimacion' | 'calculo' | 'mercado';
export type Modo = 'comprar' | 'esperar' | 'mantener' | 'actualizar';

export interface Procedencia { fuente: string; fecha: string; origen?: Origen }

export interface Bloque {
  titulo: string;
  /** Markdown: párrafos, listas, **negrita**, *cursiva*. */
  texto: string;
  estado: 'ok' | 'n/a';
  motivo?: string;
}

export interface ReportMeta {
  ticker: string;
  empresa: string;
  fecha_corte: string;
  modo: Modo;
  version: string;
  /** Veredicto corto para el índice, p. ej. «Neutral». */
  veredicto: string;
  perspectiva: string;
  /** Qué cambió frente a la versión anterior. */
  cambio?: string;
  /** Marca visible «EJEMPLO · DATOS FICTICIOS». */
  ejemplo?: boolean;
}

export interface Tabla extends Procedencia {
  columnas: string[];
  /** Formato por columna; por defecto 'texto'. */
  formatos?: Formato[];
  filas: (string | Num)[][];
  nota?: string;
}

export interface PuntoPrecio { f: string; c: Num }
export interface PuntoTecnico extends PuntoPrecio { sma50: Num; sma200: Num; rsi: Num }

export interface Consenso extends Procedencia {
  objetivo_promedio: Num; mediana: Num; minimo: Num; maximo: Num; analistas: Num;
  distribucion: { etiqueta: string; n: Num }[];
}

export interface Market extends Procedencia {
  precio: Num; fecha_precio: string;
  acciones_m: Num; capitalizacion_m: Num; deuda_neta_m: Num;
  beta: Num; min52: Num; max52: Num; volumen_m: Num;
  serie: PuntoPrecio[];
  consenso: Consenso;
}

export interface Technical extends Procedencia { sma50: Num; sma200: Num; rsi14: Num; serie: PuntoTecnico[] }

export interface Financials extends Procedencia {
  /** US$ miles de millones. */
  anual: { periodo: string; ventas: Num; fcf: Num; estimado?: boolean }[];
  trimestral: { periodo: string; ventas: Num; margen_op: Num; estimado?: boolean }[];
  mezcla_periodo: string;
  mezcla: { etiqueta: string; valor: Num }[];
  crecimiento: { etiqueta: string; valor: Num }[];
  fcf_acumulado: { periodo: string; pct: Num }[];
  bandera: 'mejorando' | 'estable' | 'deteriorando';
}

export interface History extends Procedencia {
  nombre_pares: string;
  pe_series: { periodo: string; empresa: Num; pares: Num }[];
}

export interface Caso { caso: 'bajista' | 'base' | 'alcista'; prob: Num; ventas_mm: Num; upa: Num; multiplo: Num; precio: Num; supuestos: string }
export interface Riesgo { n: number; riesgo: string; p: Num; i: Num; senal: string }

export interface Scenarios extends Procedencia {
  /** Declarados por el motor; el sitio los vuelve a calcular. */
  po: Num; potencial: Num; upa_base: Num; multiplo_base: Num;
  horizonte: string;
  casos: Caso[];
  sensibilidad: { upas: { etiqueta: string; valor: Num; origen: Origen }[]; multiplos: number[] };
  multiplos_inversa: number[];
  riesgos: Riesgo[];
}

export interface Tramo { tramo: 'A' | 'B' | 'C'; desde: Num; hasta: Num; pct_cuenta: Num; condicion: string }
export interface Entry extends Procedencia { tramos: Tramo[] }
export interface Score extends Procedencia { filas: { bloque: 'Calidad' | 'Descuento'; criterio: string; evidencia: string; puntos: Num; max: number }[] }
export interface Portfolio extends Procedencia { max_acciones: number; acciones_actuales: Num; posicion_maxima_pct: Num }

export interface ReportData {
  meta: { motor: string; generado: string; moneda: 'USD' };
  market: Market;
  technical: Technical;
  financials: Financials;
  history: History;
  scenarios: Scenarios;
  entry: Entry;
  score: Score;
  portfolio: Portfolio;
  /** Tablas de presentación por clave de bloque, p. ej. "4.estimados". */
  tablas: Record<string, Tabla>;
}

export interface Report { meta: ReportMeta; data: ReportData; blocks: Record<string, Bloque> }

// ——— Resultados del cliente ———

export interface Comprobacion {
  id: string; formula: string; formato: Formato; tolerancia: number; modo: 'rel' | 'abs';
  entradas: { nombre: string; valor: Num }[];
  estado: 'ok' | 'discrepancia' | 'sin_dato';
  declarado: Num; calculado: Num; diferencia: Num;
}

export interface FilaVerificacion { clave: string; bloque: string; titulo: string; estado: 'ok' | 'n/a' | 'falta' | 'invalido'; motivo: string | null }
export interface Verificacion {
  total: number; ok: number; na: number; faltan: number; completo: boolean;
  paginas: { n: number; titulo: string; filas: FilaVerificacion[]; ok: number; na: number; faltan: number; total: number }[];
  desconocidos: string[]; avisos: string[];
}

export interface Version { id: string; fecha: string; version: string | null; modo: Modo; cambio: string | null }
export interface EntradaReporte {
  id: string; ticker: string; fecha: string; ruta: string;
  report: Report; verificacion: Verificacion; aritmetica: Comprobacion[];
  avisos: string[]; versiones: Version[];
}
export interface Catalogo { reportes: EntradaReporte[]; errores: { ruta: string; error: string }[] }

// ——— Modelo de vista (views.js) ———

export interface Seg { t: string; b?: boolean; i?: boolean }
export interface NodoMd { tipo: 'p' | 'ul' | 'ol'; items: Seg[][] }
export interface Celda { t: string; hl?: boolean; tono?: 'pos' | 'neg' | 'muted'; num?: boolean; sinDato?: boolean }
export interface ElementoSvg { t: 'rect' | 'line' | 'poly' | 'path' | 'text' | 'circle'; [k: string]: unknown }
export interface Escena { w: number; h: number; els: ElementoSvg[]; alt: string }

export type Pieza =
  | { tipo: 'kpis'; items: { etiqueta: string; valor: string; origen: Origen; sinDato: boolean }[] }
  | { tipo: 'tabla'; titulo?: string; columnas: string[]; filas: Celda[][]; origen?: Origen; fuente?: string; fecha?: string; nota?: string }
  | { tipo: 'grafica'; titulo: string; unidad: string; origen?: Origen; fuente: string; fecha: string; escena: Escena; nota?: string }
  | { tipo: 'formula'; partes: { etiqueta: string; valor: string; origen: Origen }[]; resultado: string; estado: Comprobacion['estado'] }
  | { tipo: 'bandera'; valor: Financials['bandera']; etiqueta: string; glifo: string }
  | { tipo: 'nota'; texto: string };

export interface BloqueVM {
  clave: string; titulo: string; estado: 'ok' | 'n/a' | 'falta'; motivo: string | null;
  md: NodoMd[]; ancho: 'c' | 'm'; estilo: 'normal' | 'titular' | 'accion' | 'decision' | 'legal' | 'callout';
  piezas: Pieza[];
}
export interface PaginaVM { n: number; id: string; titulo: string; corto: string; bloques: BloqueVM[] }
