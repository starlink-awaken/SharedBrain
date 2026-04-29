---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L3
Summary: Production deployment guide for SharedBrain B-OS on Kubernetes using Helm charts.
Tags:
  - kubernetes
  - deployment
  - helm
  - production
  - operations
---

## 0. 形式化摘要 ≝

```logic
Document(K8sDeployment) :
    Define(Goal)    : 在 Kubernetes 上部署生产级 B-OS
    Define(Scope)   : Helm 安装、配置、扩容、维护
□ (Deployment_Success ↔ Pods_healthy ∧ Services_accessible ∧ Data_persisted)
Constraint: "[!!] Tested on Kubernetes 1.28+ with Helm 3.13+"
```

## 🤖 AI Semantic Context

> **AI 指引**: 用户询问 K8s 部署、生产环境、Helm 安装时使用本页。
>
> **使用时机**:
> 1. 生产环境首次部署
> 2. 扩展现有集群
> 3. 排查 K8s 相关问题
>
> **禁止行为**:
> - 不要跳过持久化存储配置
> - 不要在生产环境使用 SQLite

---

# Kubernetes Deployment Guide

> **Prerequisites**: Kubernetes 1.28+, Helm 3.13+, kubectl configured  
> **Time Required**: 30-45 minutes  
> **Difficulty**: Intermediate

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        Ingress[Ingress Controller]
        
        subgraph "B-OS Namespace"
            API[B-OS API Service]
            Health[Health Service]
            Worker[Worker Pool]
            
            subgraph "Storage"
                PG[(PostgreSQL)]
                Redis[(Redis)]
                PVC[Persistent Volume]
            end
        end
    end
    
    Users --> Ingress
    Ingress --> API
    Ingress --> Health
    API --> PG
    API --> Redis
    API --> PVC
    Worker --> API
```

---

## Step 1: Prerequisites

### Install Required Tools

```bash
# Install kubectl (if not present)
# macOS
brew install kubectl

# Linux
curl -LO "https://dl.k8s/release/$(curl -L -s https://dl.k8s/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl && sudo mv kubectl /usr/local/bin/

# Install Helm
# macOS
brew install helm

# Linux
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Verify installations
kubectl version --client
helm version
```

### Cluster Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| Nodes | 3 | 5+ |
| CPU per node | 4 cores | 8 cores |
| RAM per node | 8 GB | 16 GB |
| Storage class | Available | SSD-backed |

### Verify Cluster Access

```bash
# Check cluster connectivity
kubectl cluster-info

# Verify nodes are ready
kubectl get nodes

# Check available storage classes
kubectl get storageclass
```

---

## Step 2: Namespace and Secrets

### Create Namespace

```bash
# Create dedicated namespace
kubectl create namespace sharedbrain

# Set as default for current context
kubectl config set-context --current --namespace=sharedbrain
```

### Create Secrets

```bash
# Database credentials
kubectl create secret generic db-credentials \
  --from-literal=username=bos_user \
  --from-literal=password=$(openssl rand -base64 32) \
  --namespace=sharedbrain

# API keys (if using external services)
kubectl create secret generic api-keys \
  --from-literal=openai-key="${OPENAI_API_KEY}" \
  --from-literal=anthropic-key="${ANTHROPIC_API_KEY}" \
  --namespace=sharedbrain

# Encryption key for sensitive data
kubectl create secret generic encryption-key \
  --from-literal=key=$(openssl rand -base64 32) \
  --namespace=sharedbrain
```

---

## Step 3: Install Dependencies

### PostgreSQL (Recommended for Production)

```bash
# Add Bitnami repo
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Install PostgreSQL
helm install postgresql bitnami/postgresql \
  --namespace sharedbrain \
  --set auth.username=bos_user \
  --set auth.password="$(kubectl get secret db-credentials -n sharedbrain -o jsonpath='{.data.password}' | base64 -d)" \
  --set auth.database=bos_db \
  --set persistence.size=50Gi \
  --set persistence.storageClass=fast-ssd  # Adjust to your storage class
```

### Redis (Optional, for caching)

```bash
helm install redis bitnami/redis \
  --namespace sharedbrain \
  --set auth.enabled=false \
  --set persistence.size=10Gi
```

### Verify Dependencies

```bash
# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=postgresql --timeout=300s
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=redis-master --timeout=300s

# Check status
kubectl get pods -n sharedbrain
```

---

## Step 4: Deploy B-OS

### Using Helm Chart

```bash
# Add SharedBrain Helm repo (if published)
helm repo add sharedbrain https://charts.sharedbrain.io
helm repo update

# Install B-OS
helm install bos sharedbrain/bos \
  --namespace sharedbrain \
  --values values.yaml
```

### Manual Deployment (Without Helm Chart)

Create deployment manifest:

```yaml
# bos-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bos-api
  namespace: sharedbrain
spec:
  replicas: 3
  selector:
    matchLabels:
      app: bos-api
  template:
    metadata:
      labels:
        app: bos-api
    spec:
      containers:
      - name: bos
        image: ghcr.io/starlink-awaken/sharedbrain:latest
        ports:
        - containerPort: 7420
          name: api
        - containerPort: 8080
          name: health
        env:
        - name: BOS_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: url
        - name: REDIS_URL
          value: "redis://redis-master:6379"
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: data
          mountPath: /app/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: bos-data-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: bos-api
  namespace: sharedbrain
spec:
  selector:
    app: bos-api
  ports:
  - name: api
    port: 7420
    targetPort: 7420
  - name: health
    port: 8080
    targetPort: 8080
  type: ClusterIP
```

Apply the deployment:

```bash
kubectl apply -f bos-deployment.yaml
```

---

## Step 5: Ingress Configuration

### NGINX Ingress (Recommended)

```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: bos-ingress
  namespace: sharedbrain
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/proxy-body-size: "50m"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - api.yourdomain.com
    secretName: bos-tls
  rules:
  - host: api.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: bos-api
            port:
              number: 7420
```

Apply:

```bash
kubectl apply -f ingress.yaml
```

---

## Step 6: Scaling

### Horizontal Pod Autoscaler

```yaml
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: bos-api-hpa
  namespace: sharedbrain
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: bos-api
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
```

Apply:

```bash
kubectl apply -f hpa.yaml
```

---

## Step 7: Verification

### Check Deployment Status

```bash
# View all resources
kubectl get all -n sharedbrain

# Check pod status
kubectl get pods -n sharedbrain -w

# View logs
kubectl logs -n sharedbrain -l app=bos-api --tail=100

# Check HPA status
kubectl get hpa -n sharedbrain
```

### Test API Access

```bash
# Port forward for testing
kubectl port-forward -n sharedbrain svc/bos-api 7420:7420

# Test health endpoint
curl http://localhost:7420/health

# Test via ingress (after DNS setup)
curl https://api.yourdomain.com/health
```

---

## Step 8: Maintenance

### Updates

```bash
# Update image
kubectl set image docs/deployment/bos-api \
  bos=ghcr.io/starlink-awaken/sharedbrain:v1.1.0 \
  -n sharedbrain

# Monitor rollout
kubectl rollout status docs/deployment/bos-api -n sharedbrain

# Rollback if needed
kubectl rollout undo docs/deployment/bos-api -n sharedbrain
```

### Backup

```bash
# Backup PostgreSQL
kubectl exec -n sharedbrain postgresql-0 -- \
  pg_dump -U bos_user bos_db > backup_$(date +%Y%m%d).sql

# Backup persistent data
kubectl cp sharedbrain/bos-api-xxx:/app/data ./data-backup
```

### Monitoring Setup

See [monitoring-prometheus.md](monitoring-prometheus.md) for detailed monitoring configuration.

---

## Troubleshooting

### Pods Stuck in Pending

**Problem**: Insufficient resources or PVC binding

**Solution**:
```bash
# Check events
kubectl describe pod bos-api-xxx -n sharedbrain

# Check PVC status
kubectl get pvc -n sharedbrain

# Check storage class
kubectl get storageclass
```

### Database Connection Failures

**Problem**: Cannot connect to PostgreSQL

**Solution**:
```bash
# Verify secret
kubectl get secret db-credentials -n sharedbrain -o yaml

# Test connection from pod
kubectl exec -it bos-api-xxx -n sharedbrain -- \
  psql postgresql://bos_user:password@postgresql:5432/bos_db -c "SELECT 1"
```

### High Memory Usage

**Problem**: OOMKilled events

**Solution**:
```bash
# Check current usage
kubectl top pods -n sharedbrain

# Update resource limits
kubectl patch deployment bos-api -n sharedbrain -p \
  '{"spec":{"template":{"spec":{"containers":[{"name":"bos","resources":{"limits":{"memory":"4Gi"}}}]}}}}'
```

---

## Production Checklist

Before going live:

- [ ] TLS certificates configured
- [ ] Resource limits set
- [ ] HPA configured
- [ ] Liveness/readiness probes active
- [ ] Persistent storage configured
- [ ] Database backups scheduled
- [ ] Monitoring enabled
- [ ] Logging configured
- [ ] Secrets managed securely
- [ ] Network policies applied

---

## Next Steps

- **[Monitoring Setup](monitoring-prometheus.md)** - Configure Prometheus/Grafana
- **[Backup & Restore](backup-restore.md)** - Automated backup strategies
- **[Performance Tuning](performance-tuning.md)** - Optimize for your workload

---

*Last Updated: 2026-03-21*
