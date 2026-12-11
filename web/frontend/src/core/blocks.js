// Catálogo de los 73 bloques obligatorios. [clave, título por defecto, visual|null, ancho]
// visual: pieza calculada desde `data` (ver views.js). 'tabla' = data.tablas["p.clave"].
// ancho: 'c' completo · 'm' media columna.

/** @type {{n:number, id:string, titulo:string, corto:string, bloques:[string,string,(string|null),('c'|'m')][]}[]} */
export const PAGINAS = [
  { n: 1, id: 'portada', titulo: 'Portada y tesis', corto: 'Portada', bloques: [
    ['kpis', 'Indicadores clave', 'kpis', 'c'],
    ['titular', 'Titular', null, 'c'],
    ['quien_es', '¿Quién es?', null, 'm'],
    ['resultados', 'Resultados', null, 'm'],
    ['dona_mezcla', 'Mezcla de ventas', 'dona', 'm'],
    ['barras_crecimiento', 'Crecimiento de ventas', 'ventas_anuales', 'm'],
    ['tesis', 'Tesis de inversión', null, 'm'],
    ['valuacion', 'Valuación', null, 'm'],
    ['riesgos', 'Riesgos', null, 'm'],
    ['accion_sugerida', 'Acción sugerida', 'accion', 'm'],
    ['salida', 'Qué rompería la tesis', null, 'm'],
    ['cronologia', 'Cronología', 'tabla', 'm'],
  ] },
  { n: 2, id: 'ventajas', titulo: 'Ventajas, barreras y flujo libre', corto: 'Ventajas y FCF', bloques: [
    ['ventajas', 'Ventajas competitivas', null, 'm'],
    ['barreras', 'Barreras de entrada', null, 'm'],
    ['donde_crece', 'Dónde crece', 'crec_segmento', 'm'],
    ['flujo_libre_grafica', 'Ventas y flujo libre', 'ventas_fcf', 'm'],
    ['fcf_acumulado', 'FCF acumulado', 'fcf_acum', 'm'],
    ['calidad_utilidades', 'Calidad de utilidades', null, 'm'],
    ['compromisos_fuera_balance', 'Compromisos fuera de balance', 'tabla', 'c'],
  ] },
  { n: 3, id: 'valuacion', titulo: 'Valuación', corto: 'Valuación', bloques: [
    ['callout_po', 'Precio objetivo', 'formula_po', 'c'],
    ['que_descuenta', '¿Qué descuenta el mercado?', null, 'm'],
    ['pu_historico', 'P/U histórico', 'pe_lineas', 'm'],
    ['comparables', 'Comparables', 'tabla', 'm'],
    ['segundo_metodo', 'Segundo método', null, 'm'],
    ['sensibilidad', 'Sensibilidad UPA × múltiplo', 'sensibilidad', 'c'],
    ['valuacion_inversa', 'Valuación inversa', 'val_inversa', 'c'],
    ['retorno_por_precio', 'Retorno por precio de entrada', 'retorno_precio', 'c'],
  ] },
  { n: 4, id: 'financiera', titulo: 'Información financiera', corto: 'Financiera', bloques: [
    ['ficha_accion', 'Ficha de la acción', 'ficha', 'm'],
    ['retornos', 'Retornos', 'tabla', 'm'],
    ['multiplos', 'Múltiplos', 'tabla', 'm'],
    ['balance', 'Balance', 'tabla', 'm'],
    ['estimados', 'Estimados financieros', 'tabla', 'c'],
    ['puente_flujo', 'Puente de flujo', 'tabla', 'm'],
    ['accionistas', 'Principales accionistas', 'tabla', 'm'],
    ['insiders', 'Insiders', 'tabla', 'c'],
    ['recompras_deuda', 'Recompras y deuda', 'tabla', 'm'],
  ] },
  { n: 5, id: 'consenso', titulo: 'Consenso, precio y alcance', corto: 'Consenso', bloques: [
    ['consenso_texto', 'Consenso del mercado', 'consenso', 'm'],
    ['recomendaciones', 'Recomendaciones', 'recomendaciones', 'm'],
    ['grafica_precio_ancho', 'Precio, consenso y PO — 12 meses', 'precio_ancho', 'c'],
    ['revisiones', 'Revisiones', 'tabla', 'm'],
    ['consenso_vs_propio', 'Consenso frente a estimación propia', 'tabla', 'm'],
    ['reaccion_eventos', 'Reacción del precio a eventos', 'tabla', 'c'],
    ['banda_marca', 'Banda de marca', null, 'm'],
    ['declaraciones', 'Declaraciones y límites', null, 'm'],
  ] },
  { n: 6, id: 'negocio', titulo: 'Negocio y salud financiera', corto: 'Negocio', bloques: [
    ['resumen_negocio', 'Resumen del negocio', null, 'm'],
    ['salud_financiera', 'Salud financiera', 'bandera', 'm'],
    ['trimestres', 'Últimos cuatro trimestres', 'tabla', 'c'],
    ['ultimo_trimestre', 'Último trimestre, línea por línea', 'tabla', 'c'],
    ['deuda_balance', 'Deuda y calidad del balance', null, 'm'],
    ['graficas_trimestrales', 'Ingresos trimestrales', 'trimestrales', 'm'],
  ] },
  { n: 7, id: 'riesgos', titulo: 'Macro, riesgos y escenarios', corto: 'Riesgos', bloques: [
    ['vientos', 'Vientos a favor y en contra', null, 'm'],
    ['catalizadores', 'Catalizadores 3–12 meses', 'tabla', 'm'],
    ['mapa_riesgos', 'Mapa de riesgos', 'riesgos_tabla', 'm'],
    ['matriz_pxi', 'Matriz probabilidad × impacto', 'matriz', 'm'],
    ['alcista_bajista', 'Caso alcista vs. bajista', null, 'm'],
    ['premortem', 'Pre-mortem', null, 'm'],
    ['escenarios_tabla', 'Escenarios a 12 meses', 'escenarios_tabla', 'c'],
    ['escenarios_grafica', 'Precio y probabilidad por escenario', 'escenarios', 'c'],
  ] },
  { n: 8, id: 'decision', titulo: 'Análisis personal y decisión', corto: 'Decisión', bloques: [
    ['historia_vboveda', 'Historia con la acción', null, 'm'],
    ['filtro', 'Filtro inicial', 'tabla', 'm'],
    ['conviction_score', 'Conviction Score', 'score', 'c'],
    ['tecnico', 'Técnico', 'tecnico', 'c'],
    ['encaje_cartera', 'Encaje en la cartera', null, 'm'],
    ['mapa_entrada', 'Mapa de entrada', 'mapa_entrada', 'm'],
    ['grafica_zonas', 'Zonas de entrada frente a escenarios', 'zonas', 'm'],
    ['posicion_maxima', 'Posición máxima', 'posicion', 'm'],
    ['salida_total_parcial', 'Salida total y parcial', null, 'm'],
    ['sesgos', 'Sesgos y confianza', null, 'm'],
    ['decision', 'Decisión', 'decision', 'c'],
  ] },
  { n: 9, id: 'metodologia', titulo: 'Metodología, fuentes y declaraciones', corto: 'Metodología', bloques: [
    ['metodologia', 'Metodología aplicada', null, 'c'],
    ['fuentes', 'Fuentes y fecha de corte', 'tabla', 'c'],
    ['divergencias', 'Divergencias y limitaciones', null, 'm'],
    ['declaraciones_finales', 'Declaraciones finales', 'legal', 'm'],
  ] },
];

/** Claves "pagina.bloque" en orden. */
export const CLAVES = PAGINAS.flatMap((p) => p.bloques.map(([b]) => `${p.n}.${b}`));
export const TOTAL_BLOQUES = CLAVES.length; // 73

export const TEXTOS_OBLIGATORIOS = [
  'Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.',
  'Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.',
];
