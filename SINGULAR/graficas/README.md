# graficas/

Catálogo visual de las gráficas de `motor/gbm_lib.py` con datos FICTICIOS ("EJEMPLO").

Regenerar (desde esta carpeta):

    python -I galeria.py            # galeria.html + svg/*.svg + png/*.png
    python -I galeria.py --no-png   # sin render de Chrome

Requisitos: Python 3 y Chrome en `C:\Program Files\Google\Chrome\Application\chrome.exe` (para los PNG; ajustar `CHROME` en galeria.py si está en otra ruta). No modifica `motor/`.

Contenido: `galeria.html` (vista completa), `GALERIA.md` (documentación por gráfica, lógica de zone_chart, errores comunes), `svg/` (un SVG autónomo por gráfica), `png/` (un PNG por gráfica y componente; `_galeria_completa.png` es la página entera).
