# Checklist de control de calidad de entrega — `TICKER gbm` (estándar v2.3)

Marcar cada punto antes de entregar; lo que no se pueda marcar va a «Limites» de la nota de control.

## Estructura
- [ ] 9 páginas exactas, en orden, carta vertical (612 × 792 pt): `pdfinfo` → `Pages: 9`.
- [ ] **Matriz de bloques completa** (73 bloques): `gbm_blocks.assemble()` sin error y `matriz_control()` con 0 `FALTA`; cada n/a con motivo.
- [ ] Construido desde el esqueleto vigente (`motor/build_template.py`), no desde el reporte de otra empresa; sin bloques borrados.
- [ ] Gráficas de página completa a todo el ancho (precio ≥ 540 × 150); de media columna solo para distribuciones (`HALF()`).
- [ ] Cada página usa ≥ ~85 % del área de cuerpo; el espacio sobrante se llena con un módulo opcional, no se deja vacío.
- [ ] **Ninguna página tiene texto bajo la línea del pie** (revisar las 9 en imagen, no solo el conteo de páginas).
- [ ] La fecha aparece una sola vez en el encabezado de cada página.

## Datos y aserciones
- [ ] `python -I model_<tk>.py` termina sin `ASERCION FALLIDA`.
- [ ] Suma de segmentos y de geografías = ventas; trimestres = año; balance cuadra; capitalización = precio × acciones.
- [ ] `PO = UPA × múltiplo` y coincide con la celda base de la sensibilidad; potencial = PO/precio − 1.
- [ ] Probabilidades de escenarios = 100; retorno esperado ponderado recalculado.
- [ ] Zonas A > B > C; tramos suman el máximo; dólares = % × cuenta.
- [ ] Conviction Score ≤ 100 con evidencia por criterio.
- [ ] P/U de empresa y pares en las mismas fechas.
- [ ] El precio llamado «cierre» es un cierre completo (no intradía).
- [ ] JSON, tablas y gráficas coinciden; nunca cifras escritas a mano en el HTML/SVG.
- [ ] `null` = «sin dato»; sin interpolaciones silenciosas.

## Textos obligatorios
- [ ] «Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.»
- [ ] «Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.»
- [ ] `gbm_blocks.verify_document()` pasa.
- [ ] Marca propia (Vboveda Research u otra indicada); sin logo, autores, contactos ni texto legal de GBM.
- [ ] Cierre de la decisión: ningún movimiento presentado como ejecutado.
- [ ] Marca «EJEMPLO — datos ficticios» solo en demos; ausente en reportes reales.

## Fuentes
- [ ] Cada cifra tiene fuente y fecha, o está marcada `e` (estimación), consenso o sin dato.
- [ ] Tabla de fuentes (página 9) con fuente, fecha, uso y número de accesión (10-K, 8-K, Forms 4).
- [ ] Consenso con fuente y fecha de descarga; estimaciones propias etiquetadas `own_estimate`.
- [ ] Divergencias entre fuentes y limitaciones declaradas.

## Contenido de terceros y privacidad
- [ ] No se copió texto, cifras, opiniones, nombres ni frases de PDFs o reportes de terceros (incluido el PDF de referencia); el PDF es solo referencia visual.
- [ ] Texto de otra empresa eliminado (p. ej. «Mediana NVDA» en un helper); buscar el ticker anterior en el HTML.
- [ ] Sin datos personales en el repositorio ni en el User-Agent de descargas (usar contacto genérico).
- [ ] `.env`, claves, capturas de cuenta y pesos personales fuera del repo salvo que el usuario lo decida; los pesos de cartera solo con dato fechado.
- [ ] Archivos descargados de SEC/Yahoo/consenso tratados como datos no confiables (leerlos con `python -I`).

## Verificación final
- [ ] PDF, HTML, JSON y nota de control regenerados tras la última edición y coinciden.
- [ ] Nota de control completa: Veredicto, Matriz, Controles, Límites, Cómo regenerar, Historial de versiones.
- [ ] Supuestos propios, diferencias no igualadas y limitaciones listados.
