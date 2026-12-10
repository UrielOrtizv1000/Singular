# Prompt para Claude Design — visor web de reportes Singular

Pega el bloque siguiente en Claude Design. Sustituye los reportes en PDF por un sitio estático que lee JSON versionados en el repositorio.

````text
Diseña y construye un sitio web ESTÁTICO (solo frontend) llamado «Singular Research» que muestre reportes de inversión de 9 páginas que hoy se entregan como PDF. Los reportes se agregan como archivos JSON dentro del repositorio y el sitio los renderiza; no debe haber backend, base de datos, login, telemetría ni peticiones externas.

CONTEXTO
Singular Research es un motor en Python que produce reportes de acciones de EE. UU. de 9 páginas (formato inspirado en reportes tipo GBM Research; no es un reporte de GBM). Hay 73 bloques obligatorios repartidos en 9 páginas. El usuario es un inversionista individual en México; idioma de la interfaz: español (México). Los datos son públicos y no sensibles.

STACK
React 18 + TypeScript + Vite + Vitest, igual que la carpeta `frontend/` del repo. Sin librerías de gráficas: dibuja los gráficos como SVG en componentes propios. Despliegue previsto: GitHub Pages (ruta base configurable).

FUENTE DE DATOS
Cada reporte vive en `reports/<ticker>_<AAAA-MM-DD>/report.json`, cargado con `import.meta.glob` en tiempo de build. Formato:
{ "meta": {...}, "data": {...}, "blocks": {...} }
- `data`: el JSON numérico del motor (secciones meta, market, technical, financials, history, scenarios, entry, score, portfolio; precios y series para gráficas). Es la ÚNICA fuente de cifras: ninguna cifra se escribe a mano en la interfaz.
- `blocks`: texto editorial por bloque, con clave `"<pagina>.<bloque>"` (p. ej. `"1.titular"`, `"3.callout_po"`) y valor `{ "titulo": string, "texto": markdown, "estado": "ok" | "n/a", "motivo"?: string }`. Un bloque `n/a` muestra su título y la línea «n/a: motivo»; nunca se omite en silencio.
Define los tipos TypeScript de este contrato y un `reports/EJEMPLO_2026-12-09/report.json` con datos FICTICIOS, visiblemente marcado «EJEMPLO · DATOS FICTICIOS». Si falta un dato (`null`), muestra «sin dato»; nunca interpoles ni rellenes con 0.

PÁGINAS Y BLOQUES (una sección por página, en este orden)
1 Portada y tesis: kpis (precio objetivo, potencial, capitalización, precio), titular, quien_es, resultados, dona_mezcla, barras_crecimiento, tesis, valuacion, riesgos, accion_sugerida, salida, cronologia.
2 Ventajas, barreras y flujo libre: ventajas, barreras, donde_crece, flujo_libre_grafica (barras de ventas + línea FCF), fcf_acumulado, compromisos_fuera_balance, calidad_utilidades.
3 Valuación: callout_po (PO = UPA × múltiplo), que_descuenta, pu_historico (líneas empresa vs pares), comparables, sensibilidad (matriz UPA × múltiplo con caso base resaltado), segundo_metodo, valuacion_inversa, retorno_por_precio.
4 Información financiera: ficha_accion, retornos, multiplos, balance, estimados, puente_flujo, accionistas, insiders, recompras_deuda.
5 Consenso, precio y alcance: consenso_texto, recomendaciones (distribución), grafica_precio_ancho (12 meses a todo el ancho con consenso, PO y zonas), revisiones, consenso_vs_propio, reaccion_eventos, banda_marca, declaraciones.
6 Negocio y salud financiera: resumen_negocio, salud_financiera (bandera mejorando/estable/deteriorando), trimestres, ultimo_trimestre, deuda_balance, graficas_trimestrales.
7 Macro, riesgos y escenarios: vientos, catalizadores, mapa_riesgos, matriz_pxi, alcista_bajista, premortem, escenarios_tabla, escenarios_grafica.
8 Análisis personal y decisión: historia_vboveda, filtro, conviction_score, tecnico (precio + SMA50/200 + RSI), encaje_cartera, mapa_entrada, grafica_zonas (franjas de tramos A/B/C con líneas de precio de hoy, PO base, bajista y alcista), posicion_maxima, salida_total_parcial, sesgos, decision.
9 Metodología, fuentes y declaraciones: metodologia, fuentes, divergencias, declaraciones_finales.

EXPERIENCIA
- Inicio: índice de reportes (tarjetas por ticker con fecha, modo comprar/mantener/actualizar, PO, potencial y veredicto) con búsqueda y orden por fecha.
- Vista de reporte: navegación lateral fija con las 9 secciones y progreso de lectura; encabezado con ticker, fecha de corte, modo y versión; cada gráfico con título, unidad, fuente y fecha. Muestra el historial de versiones cuando exista.
- Panel «Verificación»: tabla de los 73 bloques con ✓ / n/a por página (equivale a la matriz de la nota de control) y aviso si falta algún bloque obligatorio.
- Aritmética visible: comprobar en el cliente PO = UPA × múltiplo, potencial = PO/precio − 1 y capitalización = acciones × precio; si no coinciden, mostrar la discrepancia, no ocultarla.
- Opcional: hoja de estilos de impresión para exportar a PDF desde el navegador.

DISEÑO
- Editorial, sobrio y denso en información; no un dashboard genérico. Base blanca, texto casi negro, tipografía IBM Plex Sans.
- Paleta (tokens): teal #006A7C, azul #3E5DA8, turquesa #2AB09E, coral #E07C44, rojo #A43A43, marino #1A2740, verde apagado #6F927D, lavanda #B5B9DF, gris #E3E3E3, panel #F4F6F8. Tema claro y oscuro.
- Fechas «Mes DD, AAAA»; montos «US$» con coma de miles y punto decimal; porcentajes con un decimal; múltiplos con «x»; años en orden cronológico; «e» marca estimaciones.
- Responsivo (móvil a escritorio), navegable con teclado, contraste AA, sin depender solo del color (patrones o etiquetas en los estados).
- Distingue siempre dato declarado, guía de la empresa, consenso, estimación propia y cálculo; usa una etiqueta discreta por cifra o tabla.

TEXTOS OBLIGATORIOS (pie y página 9)
«Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.»
«Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.»
No uses logos, nombres, contactos ni texto legal de GBM.

ENTREGA
Proyecto Vite listo para `npm install && npm run dev`, con README, pruebas de Vitest para el cargador de reportes y la verificación de bloques, y el reporte EJEMPLO funcionando de principio a fin. Explica cómo agregar un reporte nuevo (copiar su carpeta en `reports/` y hacer build).
````

## Pendiente del lado del motor

El motor hoy guarda las cifras en `data/<tk>_input.json`, pero el texto editorial está dentro de `build_<tk>.py`. Para alimentar este sitio hay que exportar también `blocks` (un `report.json` por reporte).
