# syntax=docker/dockerfile:1
# Dockerfile for the BOS D-Gateway organ.
#
# Build:  docker build -f organs/D-Gateway/deploy/Dockerfile -t sharedbrain/bos-gateway:latest .
# Run:    docker run -e BOS_CLUSTER_KEY=... -e SECRET_KEY=... -p 9000:9000 sharedbrain/bos-gateway:latest
FROM python:3.11-slim

# Install curl for the healthcheck defined in docker-compose.yml
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies before copying source so the layer is cached
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project source
COPY . .

ENV PYTHONPATH=/app

# 9000 = API gateway, 9001 = Prometheus metrics
EXPOSE 9000 9001

CMD ["python", "-m", "organs.D_Gateway.organs.api_gateway"]
