# --- compilar el frontend ---
FROM node:24-alpine AS web
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# --- runtime: backend sin dependencias + dist + reportes semilla ---
FROM node:24-alpine
ENV NODE_ENV=production PORT=8080 DB_PATH=/data/singular.db REPORTS_DIR=/app/reports STATIC_DIR=/app/frontend/dist
WORKDIR /app
COPY backend/package.json backend/
COPY backend/src backend/src
COPY reports reports
COPY --from=web /app/frontend/dist frontend/dist
RUN mkdir -p /data && chown node:node /data
USER node
VOLUME /data
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1:8080/api/health || exit 1
CMD ["node", "backend/src/server.mjs"]
