---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Logs Directory

This directory contains all log files for SharedBrain B-OS.

## Structure

```
analysis/analysis/logs/
├── app/            # Application logs
├── access/         # Access logs
├── error/          # Error logs
├── audit/          # Audit logs (365 days retention)
├── performance/    # Performance logs
└── archive/        # Archived logs (compressed)
```

## Log Rotation

| Log Type | Max Size | Max Age | Backups | Compress |
|----------|----------|---------|---------|----------|
| App | 100MB | 30 days | 10 | Yes |
| Access | 50MB | 7 days | 7 | Yes |
| Error | 100MB | 90 days | 30 | Yes |
| Audit | 500MB | 365 days | 365 | Yes |
| Performance | 50MB | 30 days | 10 | Yes |

## Archive

Logs older than retention period are compressed and moved to `archive/YYYY-MM/`.

## Monitoring

- Log growth rate monitored
- Alerts triggered if growth exceeds thresholds
- Automatic cleanup if disk space low

---
**Maintainer**: Operations Team
