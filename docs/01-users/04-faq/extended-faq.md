---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Extended FAQ

Comprehensive frequently asked questions.

## Installation & Setup

### Q: What are the minimum system requirements?

**A:** 
- **CPU:** 2 cores (4+ recommended)
- **RAM:** 4GB (8GB+ recommended)
- **Disk:** 20GB free space (50GB+ recommended for production)
- **OS:** Linux/macOS/Windows with WSL
- **Python:** 3.13 or higher

### Q: Can I run B-OS on Windows?

**A:** Yes, using WSL2 (Windows Subsystem for Linux):
```bash
# Install WSL2
wsl --install

# Then follow Linux installation inside WSL
```

Native Windows support is experimental.

### Q: How do I update B-OS?

**A:**
```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Run tests to verify
python3 -m pytest tests/unit/ -q
```

## Usage Questions

### Q: What's the difference between `bos status` and `bos health`?

**A:**
- `bos status` - Shows general system state and version
- `bos health` - Deep health check of all components

Use `bos status` for quick checks, `bos health --detailed` for troubleshooting.

### Q: How do I increase logging verbosity?

**A:**
```bash
# Command level
./bin/bos --verbose <command>

# Or set environment variable
export BOS_LOG_LEVEL=debug
./bin/bos <command>
```

### Q: Can I use B-OS without the CLI?

**A:** Yes! B-OS provides:
- HTTP API (port 7420)
- Python SDK (import from nucleus)
- WebSocket for real-time updates
- MCP (Model Context Protocol) server

## Development

### Q: How do I create a new organ?

**A:**
1. Create directory: `organs/D-MyOrgan/`
2. Implement `BaseMembrane` subclass
3. Add YAML frontmatter
4. Register in system
5. Write tests

See `docs/archive/legacy_20260428/examples/04-plugin-development/` for template.

### Q: What's the difference between an organ and a plugin?

**A:**
- **Organ:** Core system component, compiled with B-OS
- **Plugin:** External extension, loaded dynamically

Organs have full system access; plugins run in sandbox.

### Q: How do I debug my organ?

**A:**
```python
# Enable debug logging
import logging
logging.getLogger("D-MyOrgan").setLevel(logging.DEBUG)

# Use pdb
import pdb; pdb.set_trace()

# Or use IDE debugger
```

## Operations

### Q: How do I backup B-OS data?

**A:**
```bash
# Backup data directory
tar czf bos-backup-$(date +%Y%m%d).tar.gz ~/.bos/

# Or use built-in command
./bin/bos backup create --output backup.tar.gz
```

### Q: How do I monitor B-OS in production?

**A:**
1. Enable Prometheus metrics: `bos metrics --enable`
2. Configure alerts in `config/alerts.yml`
3. Use Grafana dashboards in `monitoring/grafana/`
4. Set up log aggregation

### Q: What ports does B-OS use?

**A:**
| Port | Service | Description |
|------|---------|-------------|
| 7420 | API | HTTP REST API |
| 7421 | MCP | Model Context Protocol |
| 7422 | P2P | Peer-to-peer networking |
| 8080 | Health | Health checks & metrics |

## Troubleshooting

### Q: "Connection refused" error

**A:**
1. Check if B-OS is running: `./bin/bos status`
2. Verify ports are not in use: `lsof -i :7420`
3. Check firewall rules
4. Review logs: `tail -f analysis/analysis/logs/bos.log`

### Q: High memory usage

**A:**
```bash
# Check memory usage
./bin/bos metrics | grep memory

# Clear caches
./bin/bos memory clear-cache

# Adjust limits in config/memory.yaml
```

### Q: Task stuck in "pending" state

**A:**
1. Check worker pool: `./bin/bos worker status`
2. Scale workers if needed: `./bin/bos worker scale 5`
3. Check for resource constraints
4. Review task logs: `./bin/bos task logs <id>`

## Architecture

### Q: What is BOS-URI?

**A:** BOS-URI is the addressing protocol for cross-domain communication:
```
bos://<domain>/<resource>/<action>
```

Example: `bos://D-Memory/store`

### Q: How does the layer architecture work?

**A:**
- **L0 (Z-Spore):** Core constants and DNA - immutable
- **L1 (Z-Microkernel):** Routing and facades
- **L2 (D-Domains):** Business logic organs

Dependencies flow L0 → L1 → L2 only.

### Q: What are EU (Energy Units)?

**A:** EU is the resource currency in B-OS:
- Tasks consume EU to execute
- AMM converts reputation to EU
- Prevents resource exhaustion
- Bounded execution guarantee

## Integration

### Q: How do I integrate with external APIs?

**A:** Use D-Gateway:
```python
# Forward external request
result = await call_uri(
    "bos://D-Gateway/api/forward",
    {"url": "https://api.example.com/data"}
)
```

### Q: Can B-OS work with existing databases?

**A:** Yes, configure in `config/database.yaml`:
```yaml
storage:
  backend: postgresql
  url: postgresql://user:pass@host/db
```

### Q: How do I export metrics to my monitoring system?

**A:** B-OS supports:
- Prometheus (pull)
- StatsD (push)
- Custom webhooks

See `docs/03-operations/monitoring.md` for configuration.

## Security

### Q: How is data encrypted?

**A:**
- At rest: AES-256 encryption
- In transit: TLS 1.3
- Post-quantum: ML-KEM-768 + SLH-DSA

### Q: How do I rotate API keys?

**A:**
```bash
# Generate new key
./bin/bos key rotate --service api

# Revoke old key
./bin/bos key revoke <old-key-id>
```

### Q: Where are secrets stored?

**A:** In the immunity vault:
```bash
./bin/bos secret store <key> <value>
./bin/bos secret get <key>
```

## Contributing

### Q: How do I submit a bug report?

**A:**
1. Check existing issues first
2. Include version: `./bin/bos --version`
3. Provide reproduction steps
4. Attach logs (sanitized)
5. Use issue templates

### Q: Can I contribute documentation?

**A:** Yes! Documentation contributions are welcome:
1. Fork the repository
2. Make changes in `docs/`
3. Follow style guide
4. Submit PR

### Q: What's the code review process?

**A:**
1. All changes need PR
2. Automated tests must pass
3. At least one reviewer approval
4. No layer violations
5. Documentation updated

---

*Have more questions? Ask in [Discussions](https://github.com/starlink-awaken/SharedBrain/discussions)*
