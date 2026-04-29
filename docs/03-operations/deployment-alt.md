---
Type: Guide
Layer: L1
Domain: Operations
Status: ACTIVE
Version: 1.0.0
---

# B-OS Deployment Guide

Complete guide for deploying SharedBrain B-OS in production environments.

## Table of Contents

1. [Single-Node Deployment](#single-node-deployment)
2. [Multi-Node Federation Deployment](#multi-node-federation-deployment)
3. [LLM Provider Setup](#llm-provider-setup)
4. [Configuration](#configuration)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)

---

## Single-Node Deployment

### Prerequisites

- Python 3.13+
- 4GB RAM minimum (8GB recommended)
- 10GB disk space
- Network access (for external integrations)

### Installation

#### 1. Clone Repository

```bash
git clone https://github.com/your-org/sharedbrain.git
cd sharedbrain
```

#### 2. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows
```

#### 3. Install Dependencies

```bash
pip install -r requirements/core.txt
pip install -e .
```

#### 4. Initialize System

```bash
bin/bos init
bin/bos doctor
```

### Configuration

#### Environment Variables

Create `.env` file:

```bash
# Core settings
BOS_ENV=production
BOS_LOG_LEVEL=INFO

# API ports
BOS_API_PORT=7420
BOS_HEALTH_PORT=8080
BOS_MCP_SSE_PORT=7421

# Security
SHAREDBRAIN_SOVEREIGN_KEY=your-secret-key-here

# StateMgmt
BOS_STATEMGMT_DB=/var/lib/bos/state_mgmt.db
```

#### Database Setup

```bash
# Create data directory
sudo mkdir -p /var/lib/bos
sudo chown $USER:$USER /var/lib/bos

# StateMgmt will auto-create SQLite database
```

### Start Services

#### Start Daemon

```bash
bin/bos daemon start
```

#### Verify Status

```bash
bin/bos health
bin/bos status
```

### Systemd Service (Linux)

Create `/etc/systemd/system/bos-daemon.service`:

```ini
[Unit]
Description=SharedBrain B-OS Daemon
After=network.target

[Service]
Type=simple
User=bos
WorkingDirectory=/opt/sharedbrain
Environment=PYTHONPATH=/opt/sharedbrain
Environment=BOS_ENV=production
ExecStart=/opt/sharedbrain/.venv/bin/python -m bos_daemon.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable bos-daemon
sudo systemctl start bos-daemon
sudo systemctl status bos-daemon
```

---

## Multi-Node Federation Deployment

### Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Node 1    │◄───►│   Node 2    │◄───►│   Node 3    │
│  (Leader)   │     │  (Worker)   │     │  (Worker)   │
│ D-Execution │     │ D-Harvest   │     │ D-Gateway   │
│ D-Memory    │     │ D-Voice     │     │ D-Genesis   │
└─────────────┘     └─────────────┘     └─────────────┘
```

### Prerequisites (Per Node)

- Same as single-node
- Network connectivity between nodes
- Shared storage (optional, for backups)

### Node 1 (Leader) Setup

```bash
# Set node identity
export BOS_NODE_ID="node-alpha"
export BOS_NODE_ENDPOINT="http://node-alpha.internal:7420"
export BOS_CAPABILITIES="D-Execution,D-Memory,D-Immunity"

# Initialize
bin/bos init
bin/bos daemon start
```

### Node 2 Setup

```bash
# Set node identity
export BOS_NODE_ID="node-beta"
export BOS_NODE_ENDPOINT="http://node-beta.internal:7420"
export BOS_CAPABILITIES="D-Harvest,D-Voice,D-Logos"

# Initialize
bin/bos init
bin/bos daemon start

# Register with leader
bin/bos federation join http://node-alpha.internal:7420
```

### Node 3 Setup

```bash
# Set node identity
export BOS_NODE_ID="node-gamma"
export BOS_NODE_ENDPOINT="http://node-gamma.internal:7420"
export BOS_CAPABILITIES="D-Gateway,D-Genesis,D-Economy"

# Initialize
bin/bos init
bin/bos daemon start

# Register with leader
bin/bos federation join http://node-alpha.internal:7420
```

### Verify Federation

```bash
# Check ring status
bin/bos federation status

# Expected output:
# Local node: node-alpha
# Total nodes: 3
# Nodes:
#   - node-alpha (D-Execution, D-Memory, D-Immunity)
#   - node-beta (D-Harvest, D-Voice, D-Logos)
#   - node-gamma (D-Gateway, D-Genesis, D-Economy)
```

### Docker Compose (Optional)

```yaml
# docker-compose.federation.yml
version: '3.8'

services:
  node-alpha:
    build: .
    environment:
      - BOS_NODE_ID=node-alpha
      - BOS_NODE_ENDPOINT=http://node-alpha:7420
      - BOS_CAPABILITIES=D-Execution,D-Memory,D-Immunity
    ports:
      - "17420:7420"
    networks:
      - bos-federation

  node-beta:
    build: .
    environment:
      - BOS_NODE_ID=node-beta
      - BOS_NODE_ENDPOINT=http://node-beta:7420
      - BOS_CAPABILITIES=D-Harvest,D-Voice,D-Logos
    ports:
      - "17421:7420"
    networks:
      - bos-federation
    depends_on:
      - node-alpha

  node-gamma:
    build: .
    environment:
      - BOS_NODE_ID=node-gamma
      - BOS_NODE_ENDPOINT=http://node-gamma:7420
      - BOS_CAPABILITIES=D-Gateway,D-Genesis,D-Economy
    ports:
      - "17422:7420"
    networks:
      - bos-federation
    depends_on:
      - node-alpha

networks:
  bos-federation:
    driver: bridge
```

Deploy:

```bash
docker-compose -f docker-compose.federation.yml up -d
```

---

## LLM Provider Setup

### Ollama Installation

#### Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### macOS

```bash
brew install ollama
```

#### Start Ollama

```bash
ollama serve
```

### Model Selection

Pull recommended models:

```bash
# For intent classification (fast)
ollama pull llama3.2

# For complex reasoning (slower, more capable)
ollama pull mistral
```

### B-OS Configuration

```bash
# Add to .env
BOS_LLM_PROVIDER=ollama
BOS_LLM_MODEL=llama3.2
BOS_OLLAMA_URL=http://localhost:11434
```

### Test LLM Integration

```bash
bin/bos ask "What's the system status?" --llm
```

---

## Configuration

### Core Configuration File

```yaml
# config/production.yaml
bos:
  environment: production
  log_level: INFO

  api:
    port: 7420
    host: 0.0.0.0

  security:
    sovereign_key: ${SHAREDBRAIN_SOVEREIGN_KEY}

  statemgmt:
    db_path: /var/lib/bos/state_mgmt.db

  federation:
    enabled: true
    replication_factor: 3
    heartbeat_interval: 30

  llm:
    provider: ollama
    model: llama3.2
    timeout: 30
    cache_ttl: 3600
```

### Load Configuration

```bash
export BOS_CONFIG=/path/to/production.yaml
bin/bos daemon start
```

---

## Verification

### Health Checks

```bash
# Basic health
bin/bos health

# Detailed status
bin/bos status --verbose

# Check components
bin/bos doctor
```

### Test Intent Classification

```bash
# Rule-based
bin/bos ask "Hello"

# LLM-based
bin/bos ask "What's running?" --llm
```

### Test Federation (Multi-Node)

```bash
# Check ring
bin/bos federation status

# Test cross-node routing
bin/bos ask "Harvest status" --target-node=node-beta
```

---

## Troubleshooting

### Daemon Won't Start

```bash
# Check logs
tail -f analysis/analysis/logs/bos.log

# Verify port availability
lsof -i :7420

# Check dependencies
bin/bos doctor
```

### Database Issues

```bash
# Check permissions
ls -la /var/lib/bos/

# Repair SQLite
sqlite3 /var/lib/bos/state_mgmt.db ".tables"
```

### Federation Issues

```bash
# Check network connectivity
ping node-beta.internal

# Verify DHT ring
bin/bos federation debug

# Rejoin ring
bin/bos federation leave
bin/bos federation join http://node-alpha.internal:7420
```

### LLM Issues

```bash
# Test Ollama directly
curl http://localhost:11434/api/tags

# Check B-OS LLM config
bin/bos config get llm

# Restart with debug logging
BOS_LOG_LEVEL=DEBUG bin/bos daemon start
```

---

## Security Best Practices

1. **Use strong sovereign keys**
   ```bash
   openssl rand -hex 32
   ```

2. **Enable firewall rules**
   ```bash
   # Allow only internal network
   ufw allow from 10.0.0.0/8 to any port 7420
   ```

3. **Regular backups**
   ```bash
   # Backup StateMgmt database
   cp /var/lib/bos/state_mgmt.db /backup/state_mgmt-$(date +%Y%m%d).db
   ```

4. **Monitor logs**
   ```bash
   # Set up log rotation
   logrotate /etc/logrotate.d/bos
   ```

---

## See Also

- [Operations Runbooks](./runbooks/)
- [Performance Tuning](./performance-tuning.md)
- [Backup and Recovery](./backup-recovery.md)
