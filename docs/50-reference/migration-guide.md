---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Migration Guide

Guidelines for migrating to new B-OS versions.

## Overview

This guide covers:
- Version upgrade procedures
- Data migration
- Configuration migration
- Breaking changes
- Rollback procedures

## Version Compatibility

### Semantic Versioning

B-OS follows [Semantic Versioning](https://semver.org/):

- **MAJOR** (X.y.z): Breaking changes
- **MINOR** (x.Y.z): New features, backward compatible
- **PATCH** (x.y.Z): Bug fixes, backward compatible

### Supported Upgrade Paths

| From | To | Supported | Notes |
|------|-----|-----------|-------|
| v7.x | v8.x | ✅ | Standard upgrade |
| v8.x | v9.x | ✅ | Standard upgrade |
| v7.x | v9.x | ⚠️ | Two-step recommended |
| v6.x | v9.x | ❌ | Migration required |

## Pre-Upgrade Checklist

### 1. Backup Data

```bash
# Full backup
./bin/bos backup create --output pre-upgrade-backup.tar.gz

# Verify backup
tar tzf pre-upgrade-backup.tar.gz | head

# Store backup safely
cp pre-upgrade-backup.tar.gz /backups/bos/
```

### 2. Review Release Notes

```bash
# View changelog
cat CHANGELOG.md | head -100

# Check breaking changes
./bin/bos upgrade check --target v9.0.0
```

### 3. Test in Staging

```bash
# Deploy to staging first
./bin/bos deploy --environment staging --version v9.0.0

# Run smoke tests
./bin/bos test --suite smoke

# Verify functionality
./bin/bos health --detailed
```

### 4. Notify Stakeholders

- [ ] Announce maintenance window
- [ ] Notify users of downtime
- [ ] Prepare support team
- [ ] Document rollback plan

## Upgrade Procedures

### Standard Upgrade (Minor/Patch)

```bash
# 1. Check current version
./bin/bos --version

# 2. Pull new version
git fetch origin
git checkout v8.1.0  # or: git pull origin main

# 3. Update dependencies
pip install -r requirements.txt --upgrade

# 4. Run migrations
./bin/bos migrate up

# 5. Verify installation
./bin/bos --version
./bin/bos health

# 6. Run tests
python3 -m pytest tests/ -q
```

### Major Version Upgrade

```bash
# 1. Stop services
./bin/bos daemon stop

# 2. Create full backup
./bin/bos backup create --output v8-backup.tar.gz

# 3. Export configuration
./bin/bos config export --output v8-config.yaml

# 4. Install new version
git checkout v9.0.0
pip install -r requirements.txt --upgrade

# 5. Run migration assistant
./bin/bos migrate --from 8.0.0 --to 9.0.0 --interactive

# 6. Update configuration
# Review and update config files per migration guide

# 7. Start services
./bin/bos daemon start

# 8. Verify
./bin/bos health --detailed
./bin/bos status
```

## Data Migration

### Database Migration

```bash
# List pending migrations
./bin/bos migrate list

# Run migrations
./bin/bos migrate up

# Check migration status
./bin/bos migrate status

# Rollback if needed
./bin/bos migrate down --steps 1
```

### Configuration Migration

#### Automatic Migration

```bash
# Auto-migrate config
./bin/bos config migrate --from v8 --to v9
```

#### Manual Migration

```bash
# Export old config
./bin/bos config export --output old-config.yaml

# Review changes needed
./bin/bos config diff old-config.yaml new-config.yaml

# Apply changes manually
nano config/new-config.yaml

# Validate config
./bin/bos config validate
```

### Breaking Changes Reference

#### v8 → v9 Breaking Changes

| Component | Change | Migration |
|-----------|--------|-----------|
| Config format | YAML structure changed | Use migration tool |
| API endpoints | `/api/v1/` → `/api/v2/` | Update client code |
| BOS-URI | `bos://D-X/` → `bos://x/` | Update URI calls |
| Database | Schema v5 → v6 | Run migration |

## Rollback Procedures

### Quick Rollback

```bash
# If upgrade failed, rollback immediately

# 1. Stop services
./bin/bos daemon stop

# 2. Restore previous version
git checkout v8.1.0
pip install -r requirements.txt

# 3. Restore database
./bin/bos restore --from backup-v8.tar.gz

# 4. Start services
./bin/bos daemon start

# 5. Verify
./bin/bos health
```

### Database Rollback

```bash
# If database migration failed

# 1. Stop services
./bin/bos daemon stop

# 2. Restore database
cp backup/bos.db data/bos.db

# 3. Or use database restore
./bin/bos database restore --backup backup-v8.sql

# 4. Restart
./bin/bos daemon start
```

## Version-Specific Guides

### Upgrading to v9.0.0

#### New Features
- Semantic caching
- Distributed state management
- Connection pooling

#### Migration Steps

1. **Update Configuration**
```yaml
# Add to config
state_management:
  distributed:
    enabled: true
  cache:
    semantic: true
```

2. **Update Code**
```python
# Old (v8)
from nucleus.Z_Microkernel.state import StateManager

# New (v9)
from nucleus.Z_Microkernel.facades.state_facade import StateFacade
```

3. **Database Migration**
```bash
./bin/bos migrate up --target v9
```

### Upgrading to v10.0.0

#### New Features
- Encrypted state management
- Prometheus metrics
- Enhanced security

#### Migration Steps

1. **Enable Encryption**
```bash
# Generate encryption key
./bin/bos security key generate --output encryption.key

# Update config
./bin/bos config set state.encryption.enabled true
./bin/bos config set state.encryption.key_file encryption.key
```

2. **Update Monitoring**
```yaml
# Add Prometheus config
monitoring:
  prometheus:
    enabled: true
    port: 8080
```

## Troubleshooting

### Common Issues

#### Issue: Migration fails

```bash
# Check migration status
./bin/bos migrate status

# View failed migration
./bin/bos migrate log --last

# Fix and retry
./bin/bos migrate repair
./bin/bos migrate up
```

#### Issue: Config validation fails

```bash
# Check config
./bin/bos config validate --verbose

# Reset to defaults
./bin/bos config reset --section database

# Re-apply custom settings
./bin/bos config set database.pool.max_size 50
```

#### Issue: Services won't start

```bash
# Check logs
./bin/bos logs --follow

# Verify dependencies
./bin/bos doctor

# Check ports
lsof -i :7420
```

## Testing After Upgrade

### Smoke Tests

```bash
# Basic functionality
./bin/bos status
./bin/bos health

# Core operations
./bin/bos task submit --type test --payload '{}'
./bin/bos memory store test_key test_value
./bin/bos memory get test_key
```

### Integration Tests

```bash
# Run full test suite
python3 -m pytest tests/integration/ -v

# Test specific component
python3 -m pytest tests/integration/test_memory.py -v
```

### Performance Tests

```bash
# Benchmark before/after
./bin/bos benchmark run --compare-with v8

# Check for regressions
./bin/bos benchmark compare v8-results.json v9-results.json
```

## Post-Upgrade Tasks

### 1. Verify Functionality

- [ ] All services running
- [ ] Health checks passing
- [ ] Core operations working
- [ ] Performance acceptable

### 2. Update Documentation

- [ ] Update runbooks
- [ ] Update monitoring dashboards
- [ ] Notify users of changes

### 3. Cleanup

```bash
# Remove old backups (keep last 3)
ls -t backups/ | tail -n +4 | xargs rm

# Clear temporary files
./bin/bos cleanup --temp

# Compact database
./bin/bos database vacuum
```

## Migration Checklist

### Before Upgrade

- [ ] Read release notes
- [ ] Create full backup
- [ ] Test in staging
- [ ] Announce maintenance window
- [ ] Prepare rollback plan

### During Upgrade

- [ ] Stop services gracefully
- [ ] Run migrations
- [ ] Update configuration
- [ ] Start services
- [ ] Verify health

### After Upgrade

- [ ] Run smoke tests
- [ ] Monitor metrics
- [ ] Verify all features
- [ ] Update documentation
- [ ] Announce completion

---

*For migration support, see [Troubleshooting](../03-operations/troubleshooting.md)*

*For version-specific changes, see [CHANGELOG](../../CHANGELOG.md)*
