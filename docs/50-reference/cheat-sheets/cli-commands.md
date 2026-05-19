---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# CLI Commands Cheat Sheet

Quick reference for `bos` CLI commands.

## Global Options

| Option | Description | Example |
|--------|-------------|---------|
| `--help` | Show help | `bos --help` |
| `--version` | Show version | `bos --version` |
| `--verbose` | Verbose output | `bos --verbose status` |

## System Commands

| Command | Description | Example |
|---------|-------------|---------|
| `bos status` | System status | `bos status` |
| `bos pulse` | System pulse/events | `bos pulse --limit 10` |
| `bos health` | Health check | `bos health --detailed` |
| `bos monitor` | Start monitoring | `bos monitor --watch` |

## Task Commands

| Command | Description | Example |
|---------|-------------|---------|
| `bos task submit` | Submit task | `bos task submit --type analysis` |
| `bos task list` | List tasks | `bos task list --status active` |
| `bos task status` | Task status | `bos task status <id>` |
| `bos task cancel` | Cancel task | `bos task cancel <id>` |

## Memory Commands

| Command | Description | Example |
|---------|-------------|---------|
| `bos memory store` | Store value | `bos memory store key value` |
| `bos memory get` | Retrieve value | `bos memory get key` |
| `bos memory search` | Search | `bos memory search "query"` |
| `bos memory delete` | Delete key | `bos memory delete key` |

## Common Workflows

### Check System Health
```bash
bos status
bos health
bos pulse --limit 5
```

### Submit and Monitor Task
```bash
task_id=$(bos task submit --type analysis --payload '{}')
bos task status $task_id
```

## Related

- [CLI Guide](../../01-users/03-guides/cli-guide.md)
- [API Reference](../../02-developers/03-api/README.md)
