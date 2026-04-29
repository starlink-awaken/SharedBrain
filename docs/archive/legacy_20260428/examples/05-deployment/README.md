# Deployment Examples

Configuration examples for deploying SharedBrain B-OS.

## Examples

| File | Description | Environment |
|------|-------------|-------------|
| `docker-compose.yml` | Docker Compose setup | Development |
| `docker-compose.prod.yml` | Production Docker setup | Production |
| `kubernetes/` | K8s manifests | Production |
| `systemd/` | Systemd service files | Linux servers |
| `nginx/` | Nginx reverse proxy | Production |

## Quick Start

### Docker Compose (Development)

```bash
cd docs/archive/legacy_20260428/examples/05-deployment
docker-compose -f docker-compose.yml up -d
```

### Kubernetes

```bash
kubectl apply -f docs/archive/legacy_20260428/examples/05-docs/deployment/kubernetes/
```

## Configuration

Copy the example files and customize:

```bash
# Copy Docker Compose
cp docs/archive/legacy_20260428/examples/05-docs/deployment/docker-compose.yml ./docker-compose.yml

# Edit configuration
nano docker-compose.yml

# Deploy
docker-compose up -d
```

## Documentation

- [Deployment Guide](../../docs/03-operations/deployment.md)
- [运维手册](../../docs/03-operations/runbook.md)
