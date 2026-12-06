# Servicio `app` (Node: Angular + API + WOPI + proxy a Collabora).
# Docker solo empaqueta: el comando final es el mismo que en Rise sin Docker
# (`node backend/server.mjs`). Nada de apt-get ni rutas del sistema.
FROM node:22.23.2-bookworm-slim

WORKDIR /app

# Dependencias del backend (solo producción).
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# Build de Angular con el mismo tope de memoria que en Rise.
COPY frontend/package.json frontend/package-lock.json frontend/
RUN npm ci --prefix frontend
COPY frontend frontend
RUN npm run build --prefix frontend && rm -rf frontend/node_modules frontend/.angular

COPY backend backend
# Base de conocimiento (plantillas de fichas y texto de las normas). Los PDF/Excel originales de
# conocimiento/fuentes no se copian (.dockerignore): solo sirven para regenerar.
COPY conocimiento conocimiento

ENV HOST=:: \
    PORT=8080 \
    STORAGE_DIR=/data

EXPOSE 8080
CMD ["node", "backend/server.mjs"]
