# ============================================================
# CAT SRIP Frontend — Dockerfile (Development)
# Node 20 Alpine, Vite dev server with hot-reload
# ============================================================
FROM node:20-alpine

WORKDIR /app

# Install dependencies first (separate layer for caching)
COPY package.json package-lock.json* ./
RUN npm install

# Copy source (overridden by bind-mount in dev)
COPY . .

EXPOSE 5173

# Vite must bind to 0.0.0.0 to be reachable from Nginx container
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
