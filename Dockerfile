# Use official lightweight Python image
FROM python:3.11-slim

# Prevent Python from writing .pyc files & buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

WORKDIR /app

# Install system dependencies (including curl for health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code, data storage, and static assets
COPY agent/ ./agent/
COPY api/ ./api/
COPY static/ ./static/
COPY data/ ./data/

# Expose standard Cloud Run port
EXPOSE 8080

# Run FastAPI app with Uvicorn on Cloud Run's dynamic $PORT
CMD ["sh", "-c", "uvicorn api.app:app --host 0.0.0.0 --port ${PORT:-8080}"]
