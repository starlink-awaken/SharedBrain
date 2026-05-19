---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_KnowledgeIntegration Deployment Guide

**Version**: 1.0.0
**Last Updated**: 2026-03-18

---

## 1. Deployment Overview

### 1.1 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Load Balancer                             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  API Pod 1 │  │  API Pod 2 │  │  API Pod 3 │
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │
          └───────────────┼───────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
   ┌────────────┐ ┌────────────┐ ┌────────────┐
   │  FactGraph │ │   Redis   │ │  Metrics   │
   │  (SQLite)  │ │  (Cache)  │ │ (Prometheus)│
   └────────────┘ └────────────┘ └────────────┘
```

### 1.2 Components

| Component | Description | Replicas |
|-----------|-------------|----------|
| API Server | FastAPI application | 3 |
| FactGraph | Knowledge storage | 1 |
| Redis | Caching layer | 3 |
| Prometheus | Metrics collection | 1 |

---

## 2. Prerequisites

### 2.1 System Requirements

- **CPU**: 4 cores minimum
- **Memory**: 8GB RAM minimum
- **Disk**: 50GB SSD
- **OS**: Ubuntu 20.04+ or similar

### 2.2 Software Requirements

- Python 3.11+
- Docker 20.10+
- Kubernetes 1.24+ (for production)
- Helm 3.8+

### 2.3 Network Requirements

- Inbound: 80, 443 (HTTP/HTTPS)
- Outbound: 5432 (PostgreSQL), 6379 (Redis)

---

## 3. Deployment Options

### 3.1 Development Deployment

```bash
# Using Docker Compose
cd organs/D_KnowledgeIntegration
docker-compose up -d

# Verify deployment
curl http://localhost:8000/api/v1/health
```

### 3.2 Docker Deployment

```bash
# Build image
docker build -t d-knowledge-integration:latest .

# Run container
docker run -d \
  --name d-knowledge-integration \
  -p 8000:8000 \
  -e FACTGRAPH_PATH=/data/factgraph.db \
  -e LOG_LEVEL=INFO \
  d-knowledge-integration:latest
```

### 3.3 Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace knowledge-integration

# Deploy using Helm
helm install dki ./deployments/helm \
  --namespace knowledge-integration \
  --set image.tag=latest \
  --set replicaCount=3
```

---

## 4. Configuration

### 4.1 Environment Variables

| Variable | Description | Default |
|---------|-------------|---------|
| `FACTGRAPH_PATH` | Path to FactGraph database | `/data/factgraph.db` |
| `MEMORY_GATEWAY_SECRET` | Secret for HMAC authentication | - |
| `LOG_LEVEL` | Logging level | `INFO` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |
| `API_WORKERS` | Number of API workers | `4` |
| `RATE_LIMIT` | Rate limit per minute | `100` |

### 4.2 ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: dki-config
data:
  LOG_LEVEL: "INFO"
  REDIS_URL: "redis://redis:6379"
  API_WORKERS: "4"
```

### 4.3 Secrets

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: dki-secrets
type: Opaque
stringData:
  MEMORY_GATEWAY_SECRET: "your-secret-key"
```

---

## 5. Scaling

### 5.1 Horizontal Scaling

Scale API replicas:
```bash
kubectl scale deployment dki-api --replicas=5
```

### 5.2 Vertical Scaling

Adjust resource limits:
```yaml
resources:
  requests:
    cpu: 500m
    memory: 1Gi
  limits:
    cpu: 2000m
    memory: 4Gi
```

### 5.3 Auto-scaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: dki-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: dki-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 6. Monitoring

### 6.1 Prometheus Metrics

Metrics endpoint: `GET /api/v1/metrics`

Key metrics:
- `dki_query_total` - Total queries
- `dki_query_duration_seconds` - Query latency
- `dki_pattern_extracted_total` - Patterns extracted
- `dki_adr_generated_total` - ADRs generated

### 6.2 Grafana Dashboards

Import dashboard from `monitoring/grafana/dashboards/`

### 6.3 Alerting

```yaml
groups:
- name: dki-alerts
  rules:
  - alert: HighQueryLatency
    expr: histogram_quantile(0.95, rate(dki_query_duration_seconds_bucket[5m])) > 0.1
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: High query latency detected
```

---

## 7. Backup and Recovery

### 7.1 Backup

```bash
# Backup FactGraph
kubectl exec -it factgraph-pod -- \
  sqlite3 /data/factgraph.db ".backup /backup/factgraph.db"

# Backup configuration
kubectl get configmap dki-config -o yaml > config-backup.yaml
```

### 7.2 Recovery

```bash
# Restore FactGraph
kubectl exec -it factgraph-pod -- \
  sqlite3 /data/factgraph.db < /backup/factgraph.db

# Restart pods
kubectl rollout restart deployment dki-api
```

---

## 8. Security

### 8.1 TLS Configuration

```yaml
ingress:
  tls:
  - hosts:
    - api.knowledge-integration.example.com
    secretName: dki-tls-secret
```

### 8.2 Network Policies

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: dki-network-policy
spec:
  podSelector:
    matchLabels:
      app: dki-api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: production
```

---

## 9. Troubleshooting

### 9.1 Common Issues

| Issue | Solution |
|-------|----------|
| High latency | Check Redis connection, add caching |
| OOM errors | Increase memory limits |
| Connection refused | Check service endpoints |
| 500 errors | Check logs, verify database |

### 9.2 Logs

```bash
# View logs
kubectl logs -f docs/deployment/dki-api

# Search logs
kubectl logs docs/deployment/dki-api | grep ERROR
```

### 9.3 Health Check

```bash
# Check pod health
kubectl get pods -l app=dki-api

# Check service endpoints
kubectl get endpoints dki-api
```

---

## 10. Upgrade

### 10.1 Rolling Update

```bash
# Update image
kubectl set image docs/deployment/dki-api api=dki-api:v1.1.0

# Check rollout status
kubectl rollout status docs/deployment/dki-api
```

### 10.2 Rollback

```bash
# Rollback to previous version
kubectl rollout undo docs/deployment/dki-api
```
