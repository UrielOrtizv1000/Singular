# Equivalente de Makefile para Windows. Uso: .\run.ps1 doctor|ejemplo|galeria|limpiar
param([Parameter(Mandatory=$true)][ValidateSet('doctor','ejemplo','galeria','limpiar')][string]$Target)
$ErrorActionPreference = 'Stop'; Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = 'utf-8'
$py = if ($env:PY) { $env:PY } else { 'python' }
switch ($Target) {
  'doctor'  { & $py -I scripts/doctor.py }
  'ejemplo' { & $py -I motor/build_template.py; & $py -I scripts/render_pdf.py render/EJEMPLO_gbm.html render/EJEMPLO_gbm.pdf; & $py -I scripts/verificar_pdf.py render/EJEMPLO_gbm.pdf }
  'galeria' { if (Test-Path graficas/galeria.py) { & $py -I graficas/galeria.py } else { Write-Host 'graficas/galeria.py no existe' } }
  'limpiar' { Remove-Item -Recurse -Force render -ErrorAction SilentlyContinue; Get-ChildItem reportes -Directory -ErrorAction SilentlyContinue | ForEach-Object { Remove-Item -Recurse -Force "$($_.FullName)/render" -ErrorAction SilentlyContinue }; Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force }
}
