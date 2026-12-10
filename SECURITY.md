# Política de seguridad

Singular es un proyecto personal y local-first: no expone servicios, no usa cuentas ni envía telemetría.

## Reportar una vulnerabilidad

Abre un aviso privado en la pestaña **Security → Report a vulnerability** del repositorio. No publiques detalles en un Issue público.

## Qué nunca debe entrar al repositorio

- Credenciales, tokens, claves (`.env*`, `*.pem`, `*.key`) o datos personales sensibles.
- Posiciones, saldos o capturas reales de una cuenta de inversión. El portafolio y el diario son datos privados y se quedan locales.
- Datos descargados de terceros (SEC, Yahoo, consenso): se regeneran localmente.

Si un secreto llega a un commit: **rota la credencial primero** y limpia el historial después.
