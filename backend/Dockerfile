# ============================================================
# CAT SRIP Backend — Dockerfile (Development)
# Python 3.12-slim, hot-reload via uvicorn --reload
# ============================================================
FROM python:3.12-slim

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Ensure app package is always importable (needed by alembic env.py)
ENV PYTHONPATH=/app

# Install Python dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source (will be overridden by bind-mount in dev)
COPY . .

# Create uploads directory
RUN mkdir -p /app/uploads

EXPOSE 8000

# Dev: hot-reload. Override in production with a CMD that removes --reload.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
