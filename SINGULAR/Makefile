PY ?= python
.PHONY: doctor ejemplo galeria limpiar
doctor:
	$(PY) -I scripts/doctor.py
ejemplo:
	$(PY) -I motor/build_template.py
	$(PY) -I scripts/render_pdf.py render/EJEMPLO_gbm.html render/EJEMPLO_gbm.pdf
	$(PY) -I scripts/verificar_pdf.py render/EJEMPLO_gbm.pdf
galeria:
	@if [ -f graficas/galeria.py ]; then $(PY) -I graficas/galeria.py; else echo "graficas/galeria.py no existe"; fi
limpiar:
	rm -rf render reportes/*/render
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
