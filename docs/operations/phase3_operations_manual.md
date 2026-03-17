# Phase 3 Operations Manual

FactGraph Phase 3功能运维手册 - 智能衰减与分布式同步

---

## Table of Contents

1. [Overview](#overview)
2. [Daily Operations](#daily-operations)
3. [Configuration Management](#configuration-management)
4. [Monitoring and Alerting](#monitoring-and-alerting)
5. [Troubleshooting](#troubleshooting)
6. [Performance Tuning](#performance-tuning)
7. [Backup and Recovery](#backup-and-recovery)
8. [Maintenance Procedures](#maintenance-procedures)

---

## Overview

Phase 3 introduces two major features to FactGraph:

### Adaptive Freshness (智能衰减)
Automatically reduces importance of stale knowledge based on time and access patterns.

### CRDT Distributed Sync (分布式同步)
Multi-node knowledge replication with conflict-free resolution using vector clocks.

---

## Daily Operations

### Freshness Decay Scheduling

#### Enable Automatic Decay

The `HarvestScheduler` controls freshness decay execution:

```bash
# Check scheduler status
systemctl status harvest-scheduler

# Enable decay in config
# /etc/b-os/harvest_scheduler.toml
[hypothesis.phase3]
enable_freshness_decay = true
decay_schedule = "0 2 * * *"  # Daily at 2 AM
threshold_days = 90
decay_factor = 0.5
```

#### Manual Decay Execution

```python
from organs.D_Memory.organs.fact_graph import FactGraph

fg = FactGraph()
result = fg.apply_freshness_decay(threshold_days=90, decay_factor=0.5)
print(f"Updated: {result['updated_count']}, Skipped: {result['skipped_count']}")
```

#### Monitor Decay Results

```bash
# Check recent decay executions
grep "apply_freshness_decay" /var/log/b-os/factgraph.log | tail -10

# View decay statistics via Prometheus
curl -s http://localhost:9090/metrics | grep factgraph_freshness_decay
```

### CRDT Sync Monitoring

#### Check Sync Status

```python
from organs.D_Memory.organs.fact_graph import FactGraph

fg = FactGraph()
status = fg.get_sync_status()
print(f"Total facts: {status['total_facts']}")
print(f"Contributing nodes: {status['contributing_nodes']}")
print(f"Current node: {status['current_node']}")
```

#### Verify Remote Nodes

```bash
# List configured remote nodes
cat /etc/b-os/factgraph.toml | grep -A10 "\[crdt_sync\]"

# Test connectivity to remote nodes
for node in $(cat /etc/b-os/factgraph.toml | grep remote_node | cut -d= -f2); do
    ping -c 1 $node
done
```

#### Manual Sync Trigger

```python
# Generate and merge snapshot
snapshot = local_node.generate_sync_snapshot()
remote_node.merge_remote_snapshot(snapshot)
```

---

## Configuration Management

### Freshness Configuration Constants

Located in `organs/D_Memory/organs/fact_graph.py`:

```python
# Freshness half-life base (days)
FRESHNESS_HALF_LIFE_BASE_DAYS = 30

# Access bonus parameters
FRESHNESS_ACCESS_BONUS_MAX = 0.3
FRESHNESS_ACCESS_BONUS_BASE = 0.1

# Decay defaults
FRESHNESS_DECAY_THRESHOLD_DAYS_DEFAULT = 90
FRESHNESS_DECAY_FACTOR_DEFAULT = 0.5

# Query optimization
FRESHNESS_QUERY_CANDIDATE_MULTIPLIER = 2
```

### Node ID Configuration

```bash
# Set unique node ID (required for production)
export BOS_NODE_ID="node-$(hostname)-$(uuidgen | cut -c1-8)"

# Verify configuration
python -c "
from organs.D_Memory.organs.fact_graph import FactGraph
fg = FactGraph()
print(f'Node ID: {fg._node_id}')
"
```

### Sync Configuration

```toml
# /etc/b-os/factgraph.toml
[crdt_sync]
enable = true
remote_nodes = ["node1.example.com", "node2.example.com"]
sync_interval_seconds = 300
max_snapshot_size = 5000
enable_incremental_sync = true
```

---

## Monitoring and Alerting

### Prometheus Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `factgraph_freshness_decay_executions_total` | Counter | Decay executions by status |
| `factgraph_freshness_updated_facts` | Gauge | Facts updated in last decay |
| `factgraph_crdt_sync_snapshots_generated_total` | Counter | Snapshots generated |
| `factgraph_crdt_sync_snapshots_merged_total` | Counter | Snapshots merged |
| `factgraph_crdt_sync_facts_per_snapshot` | Histogram | Snapshot size distribution |
| `factgraph_fact_freshness_score` | Gauge | Freshness scores by age |

### Key Queries

```promql
# Decay success rate
rate(factgraph_freshness_decay_executions_total{status="success"}[5m]) /
rate(factgraph_freshness_decay_executions_total[5m])

# Sync success rate
rate(factgraph_crdt_sync_snapshots_merged_total{status="success"}[5m]) /
rate(factgraph_crdt_sync_snapshots_merged_total[5m])

# Freshness distribution
sum by (age_bucket) (factgraph_fact_freshness_score)
```

### Alert Management

See [Phase 3 Alert Runbook](../monitoring/phase3_alerts_runbook.md) for detailed alert handling procedures.

---

## Troubleshooting

### High Memory Usage

**Symptoms**: Process memory grows over time

**Diagnosis**:
```bash
# Check fact count
sqlite3 /path/to/fact_graph.db "SELECT COUNT(*) FROM fact_triples;"

# Check vector clock sizes
sqlite3 /path/to/fact_graph.db "
    SELECT AVG(LENGTH(vector_clock)) as avg_vc_size
    FROM fact_triples
    WHERE vector_clock IS NOT NULL;
"
```

**Solutions**:
1. Run freshness decay to reduce stale facts
2. Archive old facts to cold storage
3. Reduce vector clock retention period

### Sync Failures

**Symptoms**: `CRDTSyncFailed` alert firing

**Diagnosis**:
```bash
# Check network connectivity
ping <remote-node>

# Check sync logs
grep "CRDT.*error\|merge.*failed" /var/log/b-os/factgraph.log | tail -20

# Verify node IDs are unique
grep "BOS_NODE_ID" /var/log/b-os/factgraph.log
```

**Solutions**:
1. Fix network connectivity
2. Ensure unique BOS_NODE_ID per node
3. Increase sync timeout for large snapshots

### Slow Decay Performance

**Symptoms**: Decay takes > 5 minutes

**Diagnosis**:
```bash
# Check database size
du -h /path/to/fact_graph.db

# Check stale fact count
sqlite3 /path/to/fact_graph.db "
    SELECT COUNT(*)
    FROM fact_triples
    WHERE timestamp < datetime('now', '-90 days')
    AND access_count < 5;
"
```

**Solutions**:
1. Run decay more frequently (reduce batch size)
2. Add database indexes
3. Increase timeout in HarvestScheduler config

---

## Performance Tuning

### Freshness Calculation

| Parameter | Default | Tuning Guide |
|-----------|---------|--------------|
| `FRESHNESS_HALF_LIFE_BASE_DAYS` | 30 | Lower = faster decay, Higher = slower decay |
| `FRESHNESS_ACCESS_BONUS_MAX` | 0.3 | Cap access bonus impact (0.0 - 1.0) |
| `threshold_days` | 90 | Days before decay applies (30 - 365) |

### Sync Optimization

| Parameter | Default | Tuning Guide |
|-----------|---------|--------------|
| `sync_interval_seconds` | 300 | Lower = fresher data, Higher = less overhead |
| `max_snapshot_size` | 5000 | Cap snapshot size to prevent timeout |
| `enable_incremental_sync` | true | Disable for full syncs only |

### Database Tuning

```sql
-- Add indexes for performance
CREATE INDEX IF NOT EXISTS idx_freshness_timestamp
ON fact_triples(timestamp);

CREATE INDEX IF NOT EXISTS idx_freshness_access
ON fact_triples(access_count);

-- Analyze query plan
EXPLAIN QUERY PLAN
SELECT * FROM fact_triples
WHERE timestamp < ? AND access_count < 5;
```

---

## Backup and Recovery

### Backup Strategy

```bash
#!/bin/bash
# Daily backup script
BACKUP_DIR="/backups/factgraph"
DATE=$(date +%Y%m%d)

# 1. Stop writes (optional, for consistency)
# systemctl stop harvest-scheduler

# 2. Copy database
cp /path/to/fact_graph.db "$BACKUP_DIR/fact_graph_$DATE.db"

# 3. Export to SQL (optional)
sqlite3 /path/to/fact_graph.db ".dump" > "$BACKUP_DIR/fact_graph_$DATE.sql"

# 4. Resume writes
# systemctl start harvest-scheduler

# 5. Compress old backups
find "$BACKUP_DIR" -name "fact_graph_*.db" -mtime +7 -exec gzip {} \;
```

### Recovery Procedures

```bash
# Stop services
systemctl stop factgraph harvest-scheduler

# Restore from backup
cp /backups/factgraph/fact_graph_20260317.db /path/to/fact_graph.db

# Verify integrity
sqlite3 /path/to/fact_graph.db "PRAGMA integrity_check;"

# Restart services
systemctl start factgraph harvest-scheduler
```

### Export Before Decay

```python
# Optional: Export data before irreversible decay
import sqlite3
import json

conn = sqlite3.connect("fact_graph.db")
cursor = conn.execute("""
    SELECT sub, pred, obj, importance, timestamp
    FROM fact_triples
    WHERE timestamp < datetime('now', '-90 days')
""")

with open("pre_decay_export.json", "w") as f:
    json.dump([dict(row) for row in cursor], f)
```

---

## Maintenance Procedures

### Weekly Tasks

- [ ] Review alert history for anomalies
- [ ] Check database growth rate
- [ ] Verify sync success rate > 95%
- [ ] Review freshness distribution

### Monthly Tasks

- [ ] Run full database integrity check
- [ ] Archive old snapshots
- [ ] Review and tune configuration constants
- [ ] Update documentation with learned patterns

### Quarterly Tasks

- [ ] Full backup restore drill
- [ ] Capacity planning review
- [ ] Performance baseline update
- [ ] Security audit of node access

---

## Emergency Procedures

### Disable Phase 3 Features

If critical issues occur:

```bash
# 1. Stop automatic decay
sed -i 's/enable_freshness_decay = true/enable_freshness_decay = false/' \
    /etc/b-os/harvest_scheduler.toml

# 2. Stop sync
# /etc/b-os/factgraph.toml
[crdt_sync]
enable = false

# 3. Restart services
systemctl restart harvest-scheduler factgraph
```

### Force Full Resync

```python
# Reset sync state
import sqlite3
conn = sqlite3.connect("fact_graph.db")
conn.execute("DELETE FROM sync_state WHERE source_node != ?", (local_node_id,))
conn.commit()
```

---

**Version**: 1.0.0
**Updated**: 2026-03-17
**Maintainer**: D-Memory Team
