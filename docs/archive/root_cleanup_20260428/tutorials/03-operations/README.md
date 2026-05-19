# Operations Tutorial

Deploy and operate SharedBrain B-OS in production.

## Overview

By the end of this tutorial, you will:
- ✅ Deploy B-OS using Docker
- ✅ Configure monitoring and alerting
- ✅ Perform health checks
- ✅ Handle common operational tasks

**Time:** 45 minutes  
**Level:** Advanced  
**Prerequisites:** Basic Docker knowledge

## Table of Contents

1. [Pre-Deployment Checklist](#step-1-pre-deployment-checklist-5-min)
2. [Docker Deployment](#step-2-docker-deployment-15-min)
3. [Monitoring Setup](#step-3-monitoring-setup-15-min)
4. [Health Checks](#step-4-health-checks-10-min)

## Step 1: Pre-Deployment Checklist (5 min)

### System Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4GB | 8GB+ |
| Disk | 20GB | 50GB+ SSD |
| Network | 100Mbps | 1Gbps |

### Checklist

- [ ] Server meets requirements
- [ ] Docker installed
- [ ] Docker Compose installed
- [ ] Domain configured (if using)
- [ ] SSL certificates ready (if using)
- [ ] Backup strategy defined

### Environment Variables

Create `.env` file:

```bash
# Copy example
cp .env.example .env

# Edit
nano .env
```

Key variables:
```
BOS_ENV=production
BOS_LOG_LEVEL=warn
BOS_API_PORT=7420
BOS_HEALTH_PORT=8080
```

## Step 2: Docker Deployment (15 min)

### 2.1 Copy Deployment Files

```bash
# Copy example deployment files
cp -r docs/archive/legacy_20260428/examples/05-deployment ./deployment
cd deployment
```

### 2.2 Review Configuration

```bash
# Review docker-compose.yml
cat docker-compose.yml

# Key services:
# - bos: Main application
# - prometheus: Metrics
# - grafana: Dashboards
# - redis: Cache (optional)
```

### 2.3 Start Services

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f bos
```

### 2.4 Verify Deployment

```bash
# Health check
curl http://localhost:8080/health

# API check
curl http://localhost:7420/api/v1/status
```

## Step 3: Monitoring Setup (15 min)

### 3.1 Access Grafana

```bash
# Open Grafana (default credentials: admin/admin)
open http://localhost:3000

# Or
curl http://localhost:3000
```

### 3.2 Configure Prometheus Data Source

1. Go to Configuration → Data Sources
2. Add Prometheus
3. URL: `http://prometheus:9090`
4. Save & Test

### 3.3 Import Dashboards

```bash
# Copy dashboards
cp -r ../../monitoring/grafana/dashboards ./grafana/

# Restart Grafana
docker-compose restart grafana
```

### 3.4 Set Up Alerts

Create `prometheus/alerts.yml`:

```yaml
groups:
  - name: bos-alerts
    rules:
      - alert: BOSDown
        expr: up{job="sharedbrain-bos"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "B-OS is down"
          
      - alert: HighMemoryUsage
        expr: memory_usage_percent > 85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage"
```

## Step 4: Health Checks (10 min)

### 4.1 Built-in Health Checks

```bash
# Basic health
curl http://localhost:8080/health

# Detailed health
curl http://localhost:8080/health/detailed

# Readiness probe
curl http://localhost:8080/ready

# Liveness probe
curl http://localhost:8080/live
```

### 4.2 Custom Health Checks

```bash
# Create health check script
cat > health_check.sh << 'EOF'
#!/bin/bash
# Health check script

HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/health)

if [ "$HTTP_STATUS" == "200" ]; then
    echo "✅ System healthy"
    exit 0
else
    echo "❌ System unhealthy (HTTP $HTTP_STATUS)"
    exit 1
fi
EOF

chmod +x health_check.sh
```

### 4.3 Automated Monitoring

Set up cron job:

```bash
# Edit crontab
crontab -e

# Add health check every 5 minutes
*/5 * * * * /path/to/health_check.sh >> /var/log/bos-health.log 2>&1
```

## ✅ Verification Checklist

- [ ] Docker containers running
- [ ] Health endpoint returns 200
- [ ] API responds correctly
- [ ] Grafana accessible
- [ ] Prometheus scraping metrics
- [ ] Alerts configured
- [ ] Backup strategy tested
- [ ] Documentation updated

## 🔧 Common Operations

### View Logs

```bash
# All services
docker-compose logs

# Specific service
docker-compose logs -f bos

# Last 100 lines
docker-compose logs --tail=100 bos
```

### Update Deployment

```bash
# Pull latest images
docker-compose pull

# Restart with new version
docker-compose up -d

# Verify
docker-compose ps
```

### Backup Data

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker run --rm -v sharedbrain_bos-data:/data -v $(pwd):/backup alpine tar czf /backup/bos-backup-$DATE.tar.gz /data
```

### Scale Services

```bash
# Scale B-OS instances
docker-compose up -d --scale bos=3
```

## 🚨 Troubleshooting

### Issue: "Connection refused"

```bash
# Check if containers are running
docker-compose ps

# Check logs
docker-compose logs bos

# Restart
docker-compose restart bos
```

### Issue: "Out of memory"

```bash
# Check memory usage
docker stats

# Add swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Issue: "High CPU usage"

```bash
# Identify culprit
docker stats --no-stream

# Check logs for errors
docker-compose logs --tail=100 | grep ERROR
```

## 📚 Related Documentation

- [Deployment Guide](../../../../03-operations/deployment.md)
- [运维手册](../../../../03-operations/runbook.md)
- [故障排查](../../../../03-operations/troubleshooting.md)

## 🎉 Congratulations!

You've deployed B-OS in production!

Remember:
- Monitor regularly
- Keep backups
- Update promptly
- Document changes
