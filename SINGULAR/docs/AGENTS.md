# AGENTS.md — guía para agentes de IA

Lee esto al abrir el repositorio de Singular Research. Es corto a propósito.

## Lectura obligatoria (en este orden)

1. [`../README.md`](../README.md): qué es el proyecto y cómo se usa.
2. El **estándar** de reporte (plantilla tipo GBM, versión vigente v2.3): estructura de nueve páginas y matriz de bloques.
3. [`../motor/gbm_blocks.py`](../motor/gbm_blocks.py): la matriz real de 73 bloques (`MATRIX`) y `REQUIRED_TEXT`.
4. [ARQUITECTURA.md](ARQUITECTURA.md), [FLUJO.md](FLUJO.md), [METODO_ANALISIS.md](METODO_ANALISIS.md) según la tarea.

## Reglas

- **Sin secretos ni datos personales** en archivos, logs ni peticiones externas (ni saldos, cuentas, correos, nombres). User-Agent de SEC genérico.
- **No inventar cifras.** Sin fuente, fecha y categoría de ledger: escribe **sin dato**. No interpolar ni copiar el valor de otro periodo.
- **Textos obligatorios** (verificados por `gbm_blocks.verify_document`):
  - «Elaborado con IA personal. Formato inspirado en GBM Research; no es un reporte de GBM.»
  - «Uso personal y educativo. No es asesoramiento financiero, fiscal ni legal; no garantiza resultados; la decisión es mía.»
- **No borrar bloques.** Si no aplica: `G.na(titulo, motivo)`.
- No usar logo, nombres, contactos ni texto legal de GBM; no reutilizar cifras ni frases del reporte de referencia.
- Probabilidades, zonas y posición máxima son **juicio propio**, no calibrado ni consejo.
- **No `git add`, commit ni push sin permiso expreso.**
- Escribe solo en la zona que te asignaron (ver [SUBAGENTES.md](SUBAGENTES.md)). Nada destructivo.
- Antes de citar una función o archivo, verifica que existe (búsqueda en `motor/`).
- Verifica **visualmente** las nueve páginas del PDF; no basta contar páginas.
- Entorno: Windows; Python estándar; Chrome para el PDF; `pdftoppm` para las imágenes de revisión.

## Comandos útiles

```bash
# Ejemplo ficticio -> HTML (desde motor/)
python build_template.py

# Descarga de datos (SEC pide contacto genérico en User-Agent)
python collect_template.py TICKER CIK10 PAR1:CIK PAR2:CIK --out RUTA/data
python insiders_template.py TICKER CIK_SIN_CEROS AAAA-MM-DD RUTA/data

# PDF desde el HTML (Chrome headless)
chrome --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=salida.pdf entrada.html

# Páginas como PNG para revisión visual
pdftoppm -r 110 -png salida.pdf pagina
```

```python
import gbm_blocks as B
B.check(blocks)            # (faltantes, n_a)
B.matriz_control(blocks)   # tabla ✓ / n/a para la nota de control
B.assemble(blocks)         # ValueError si falta un bloque obligatorio
B.verify_document(html)    # textos obligatorios presentes
```

Búsqueda rápida: `grep -n "^def " motor/gbm_lib.py` lista los helpers visuales; `grep -n "^def " motor/gbm_model.py` los de datos.

## Antes de entregar

- [ ] `assemble()` sin error; `matriz_control()` guardada en la nota de control.
- [ ] Aserciones aritméticas pasan (PO = UPA × múltiplo, mezcla = 100 %, probabilidades = 100).
- [ ] Nueve páginas revisadas a vista; nada bajo el pie; ≥ ~85 % de uso.
- [ ] Sin datos personales; sin cifras sin fuente.
- [ ] Reporte final con rutas absolutas e incoherencias halladas.
