import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Desarrollo: `npm run dev` (5173) reenvía /api al backend (8080). Producción: el backend sirve dist/.
export default defineConfig({
  base: process.env.BASE_PATH ?? '/',
  plugins: [react()],
  server: { proxy: { '/api': process.env.API_URL ?? 'http://localhost:8080' } },
  test: { environment: 'node', include: ['src/**/*.test.ts'] },
});
