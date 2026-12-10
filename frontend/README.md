# Singular — prototipo visual

Espacio de trabajo de demostración para Singular: lista de seguimiento, expediente por empresa (precio y múltiplo histórico, rango de valor, salud del negocio, situaciones análogas y tesis personal) y tema claro/oscuro.

**Solo visual.** Todos los datos son ficticios y están marcados como tales (`EMPRESA FICTICIA`, `DEMO VISUAL · DATOS FICTICIOS`). No hay cálculos financieros, backend, persistencia ni peticiones externas. Contexto y límites en [`../PRODUCT.md`](../PRODUCT.md).

## Comandos

```bash
npm install
npm run dev      # desarrollo
npm test         # Vitest + Testing Library
npm run lint     # oxlint
npm run build    # tsc -b && vite build
```

## Estructura

```text
src/
├── main.tsx          punto de entrada (renderiza Workspace)
├── Workspace.tsx     tablero, lista de seguimiento y expediente
├── data/demoData.ts  datos sintéticos
├── *.css             estilos
└── App.test.tsx      prueba de navegación al expediente
```

Stack: React 18, TypeScript, Vite, Vitest, Testing Library, oxlint.
