# El equipo de agentes de IA

Singular Research se desarrolla con un «equipo» de agentes de IA coordinado por una persona (gerente de proyecto). Cada agente tiene un rol, una **zona de escritura exclusiva** y un reporte final obligatorio. La persona decide; los agentes proponen y ejecutan.

## 1. Roles y entregables

| Rol | Entrega | Zona de escritura |
|---|---|---|
| **Analista de empresa** | `data/<tk>_input.json` y `model_<tk>.py` con cifras transcritas y aserciones; texto analítico (tesis, riesgos, escenarios, zonas) con categoría de ledger | `reportes/<empresa>_<fecha>/` (modelo y datos) |
| **Ingeniero de reportes** | `build_<tk>.py` desde el esqueleto, HTML, PDF y páginas renderizadas; `matriz_control()` | `reportes/<empresa>_<fecha>/` (build y render) |
| **Bibliotecario de graficas** | Catálogo de gráficas SVG de `gbm_lib` con ejemplos y reglas de uso (`HALF`, tamaños) | `graficas/` |
| **Arquitecto de plantillas** | Plantillas parametrizadas por modo y sector; esqueleto sin texto de otra empresa | `plantillas/` |
| **Ingeniero de portabilidad** | Scripts de instalación/ejecución en Windows y otros sistemas; chequeo de Chrome, `pdftoppm`, Python; rutas relativas | `scripts/` |
| **Redactor técnico** | Documentación: arquitectura, flujo, método, glosario, guía de agentes, índice | `docs/` |
| **Curador de ejemplos** | Reportes de ejemplo **ficticios** o públicos, con marca EJEMPLO, y su verificación | `ejemplos/` |
| **QA / Revisor** | Informe de revisión: matriz, aritmética, 9 páginas a vista, textos obligatorios, privacidad. **No corrige**, reporta | Ninguna (solo lectura; informe en la respuesta) |

El **motor** (`motor/`) lo modifica solo el Ingeniero de reportes o el Arquitecto de plantillas, y nunca dos a la vez. El README raíz lo escribe un único agente designado.

## 2. Zonas de escritura disjuntas

```
SINGULAR/
├── motor/       -> Ingeniero de reportes / Arquitecto (uno a la vez)
├── graficas/    -> Bibliotecario de graficas
├── plantillas/  -> Arquitecto de plantillas
├── ejemplos/    -> Curador de ejemplos
├── scripts/     -> Ingeniero de portabilidad
├── data/        -> solo lectura salvo collect (fuente incrustada)
├── reportes/    -> Analista + Ingeniero de reportes (una carpeta por empresa)
├── docs/        -> Redactor técnico
└── README.md    -> agente designado
```

Regla: **un agente nunca escribe fuera de su zona**. Si necesita un cambio ajeno, lo pide a la persona coordinadora o lo deja anotado en su reporte final. Esto evita conflictos de edición concurrente y hace trazable quién cambió qué. Los enlaces entre zonas son rutas relativas, aunque el destino aún no exista.

## 3. Plantilla de brief para un subagente

```markdown
# Brief: <título corto>

## Contexto
Qué es el proyecto, qué parte toca, qué existe ya (rutas), qué estándar aplica y su versión.

## Tarea
Qué debe producir, en pasos acotados. Qué NO es parte de la tarea.

## Entregables
Archivos exactos (ruta, formato, idioma) y criterios de aceptación verificables.

## Restricciones
- Zona de escritura permitida: <carpeta>. Solo lectura en el resto.
- Sin git add/commit/push salvo permiso expreso.
- Sin secretos, credenciales ni datos personales; sin cifras inventadas ("sin dato").
- Dependencias permitidas / prohibidas. Cosas destructivas prohibidas.

## Reporte final
Breve: archivos creados/modificados (rutas absolutas), cómo se verificó,
incoherencias o dudas halladas, qué queda pendiente.
```

## 4. Ejemplos de brief (resumidos)

### Ejemplo A: Ingeniero de portabilidad

```markdown
# Brief: scripts de ejecución en Windows

## Contexto
Singular Research genera reportes de 9 páginas con motor/ (Python estándar) y Chrome
headless para el PDF. Estándar: plantilla GBM v2.3. Hoy el flujo se corre a mano.

## Tarea
Crear scripts que (1) verifiquen Python 3.12+, Chrome y pdftoppm, (2) ejecuten
`motor/build_template.py` y generen el PDF de ejemplo, (3) no dependan de rutas absolutas.

## Entregables
scripts/check_entorno.ps1, scripts/render_ejemplo.ps1; cada uno con mensaje claro si falta
una herramienta. Criterio: render del ejemplo produce un PDF de 9 páginas.

## Restricciones
Escribir solo en scripts/. Sin instalar nada global ni borrar archivos. Sin git.
Rutas con comillas (espacios). Python con -I si lee archivos descargados.

## Reporte final
Archivos creados, comando para probarlos, resultado de la prueba (número de páginas),
herramientas faltantes detectadas.
```

### Ejemplo B: Analista de empresa (actualizar tras un 10-Q)

```markdown
# Brief: actualizar reporte de <TICKER> tras el 10-Q

## Contexto
Reporte vigente en reportes/<empresa>_<fecha>/ (modo actualizar). El 8-K de resultados ya
estaba incorporado; el 10-Q se presentó después del cierre del último corte.

## Tarea
1. Copiar build y model a *_before_10q.py (conservar versión previa).
2. Leer el 10-Q (notas de segmentos, geografía, deuda, controles) y transcribir con aserciones.
3. Escribir apply_10q.py con parches assert-antes-de-reemplazar.
4. Regenerar HTML/PDF; revisar 9 páginas.

## Entregables
apply_10q.py, build/model actualizados, nota de control con «antes -> ahora».

## Restricciones
Solo reportes/<empresa>_<fecha>/. No cambiar escenarios ni zonas sin justificarlo como
juicio propio. Cifra sin fuente = «sin dato». Sin git.

## Reporte final
Qué cambió y qué no, aserciones ejecutadas, divergencias entre 8-K y 10-Q, pendientes.
```

## 5. Reglas del equipo

1. **No hacer commit ni push sin permiso expreso** de la persona coordinadora (ni `git add`).
2. **No tocar datos ajenos:** solo la zona asignada; el resto es lectura.
3. **Privacidad:** nada de saldos, cuentas, credenciales, correos ni nombres personales en el repo, en documentos ni en peticiones a servicios externos. Los reportes de ejemplo usan datos públicos o ficticios etiquetados EJEMPLO.
4. **No inventar cifras.** Sin fuente = «sin dato».
5. **Verificar visualmente cada página** del PDF (nueve); contar páginas no demuestra fidelidad.
6. **Verificar lo que se cita:** nombres de funciones y archivos se comprueban con búsqueda antes de documentarlos.
7. **Reportar incoherencias** entre estándar y código en vez de ocultarlas.
8. **Nada destructivo:** sin borrados, sin sobrescribir trabajo ajeno, sin instalar software global sin permiso.
9. **Reporte final breve**, con rutas absolutas y qué se verificó.
10. **Un solo escritor por archivo.** Si dos roles lo necesitan, se secuencian.

Ver [AGENTS.md](AGENTS.md) para la guía que lee un agente al abrir el repositorio.
