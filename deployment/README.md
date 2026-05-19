---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS — Deployment Guide

B-OS Daemon exposes three ports:

| Port | Service |
|------|---------|
| **7420** | FastAPI RPC / Session-management API (`BOS_API_PORT`) |
| **7421** | MCP Server (`BOS_MCP_PORT`) |
| **8080** | Health / readiness / metrics (`BOS_HEALTH_PORT`) |

---

## 0. Prerequisites — `.env` file

All deployment methods read from a `.env` file in the project root.
Create `/Volumes/Model/Workspace/SharedBrain/.env` (or `/opt/sharedbrain/.env` for Linux):

```env
# B-OS core
BOS_API_PORT=7420
BOS_MCP_PORT=7421
BOS_HEALTH_PORT=8080

# Optional overrides
# BOS_LOG_LEVEL=INFO
# BOS_DATA_DIR=/app/data
```

---

## 1. Docker Compose (recommended)

### Build and start

```bash
cd /Volumes/Model/Workspace/SharedBrain
docker compose -f docs/deployment/docker-compose.yml up -d --build
```

### Scale background workers

```bash
docker compose -f docs/deployment/docker-compose.yml up -d --scale bos-worker=2
```

### Check status & logs

```bash
docker compose -f docs/deployment/docker-compose.yml ps
docker compose -f docs/deployment/docker-compose.yml logs -f bos-daemon
```

### Stop

```bash
docker compose -f docs/deployment/docker-compose.yml down
```

### Data persistence

Named volumes keep SQLite databases and logs across container restarts:

| Volume | Container path | Purpose |
|--------|---------------|---------|
| `bos_data` | `/app/data` | SQLite databases |
| `bos_logs` | `/app/logs` | Application logs |

---

## 2. systemd (Linux server)

### Install steps

```bash
# 1. Create system user
sudo useradd --system --shell /bin/false --home /opt/sharedbrain sharedbrain

# 2. Copy project files
sudo cp -r /path/to/SharedBrain /opt/sharedbrain
sudo chown -R sharedbrain:sharedbrain /opt/sharedbrain

# 3. Create virtualenv and install dependencies
sudo -u sharedbrain python3.13 -m venv /opt/sharedbrain/.venv
sudo -u sharedbrain /opt/sharedbrain/.venv/bin/pip install -r /opt/sharedbrain/requirements/core.txt

# 4. Create data and log directories
sudo -u sharedbrain mkdir -p /opt/sharedbrain/data /opt/sharedbrain/logs

# 5. Copy and configure .env
sudo cp /opt/sharedbrain/.env.example /opt/sharedbrain/.env
sudo chown sharedbrain:sharedbrain /opt/sharedbrain/.env
sudo chmod 600 /opt/sharedbrain/.env

# 6. Install service unit
sudo cp /opt/sharedbrain/deployment/sharedbrain-bos.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sharedbrain-bos
sudo systemctl start sharedbrain-bos
```

### Manage service

```bash
sudo systemctl status sharedbrain-bos
sudo journalctl -u sharedbrain-bos -f          # live logs
sudo systemctl restart sharedbrain-bos
sudo systemctl stop sharedbrain-bos
```

---

## 3. macOS launchd

### Adjust paths

Edit `docs/deployment/com.sharedbrain.bos.plist` and update:

- `ProgramArguments[0]` — path to your virtualenv Python, e.g.
  `/Volumes/Model/Workspace/SharedBrain/.venv/bin/python`
- `WorkingDirectory` — project root
- `StandardOutPath` / `StandardErrorPath` — preferred log paths

### Install

```bash
# Create log directory
mkdir -p ~/Library/Logs

# Copy plist to LaunchAgents (per-user, runs at login)
cp /Volumes/Model/Workspace/SharedBrain/deployment/com.sharedbrain.bos.plist \
   ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# Load immediately
launchctl load ~/Library/LaunchAgents/com.sharedbrain.bos.plist
```

For system-wide (runs at boot, all users), use `/Library/LaunchDaemons/` and `sudo launchctl`.

### Manage

```bash
# Check status
launchctl list | grep sharedbrain

# Stop
launchctl unload ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# Restart
launchctl unload ~/Library/LaunchAgents/com.sharedbrain.bos.plist
launchctl load   ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# Live logs
tail -f ~/Library/Logs/sharedbrain-bos.log
tail -f ~/Library/Logs/sharedbrain-bos-error.log
```

---

## 4. Environment variables reference

| Variable | Default | Description |
|----------|---------|-------------|
| `BOS_API_PORT` | `7420` | FastAPI daemon port |
| `BOS_MCP_PORT` | `7421` | MCP Server port |
| `BOS_HEALTH_PORT` | `8080` | Health / metrics port |
| `BOS_LOG_LEVEL` | `INFO` | Logging verbosity |
| `BOS_DATA_DIR` | `./data` | SQLite database directory |

---

## 5. Health check

```bash
curl http://localhost:8080/health
curl http://localhost:8080/ready
curl http://localhost:8080/metrics
```

All three routes are served by the lightweight built-in HTTP server in `bin/bos_daemon/main.py`.
