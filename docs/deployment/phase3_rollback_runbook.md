# Phase 3 Rollback Runbook

**Version**: 1.0
**Date**: 2025-03-17
**Component**: Knowledge Harvest - Phase 3 Features

---

## Overview

This runbook provides step-by-step procedures for rolling back Phase 3 features in case of critical issues. Always prioritize system stability over feature availability.

## Rollback Decision Matrix

### Immediate Rollback Required (SEV-1)
Execute rollback immediately without waiting for approval:

| Trigger | Action | Time to Execute |
|---------|--------|-----------------|
| Data loss or corruption detected | Emergency rollback | <5 minutes |
| Service unavailability >5 minutes | Emergency rollback | <5 minutes |
| Critical security vulnerability exposed | Emergency rollback | <5 minutes |
| P99 latency >2x baseline for 15+ minutes | Emergency rollback | <10 minutes |
| Error rate >5% sustained | Emergency rollback | <10 minutes |

### Considered Rollback (SEV-2/SEV-3)
Consult with on-call lead before rollback:

| Trigger | Action | Decision Timeline |
|---------|--------|-------------------|
| Performance degradation 20-50% | Consider rollback | 30 minutes |
| Feature not working as designed | May proceed with fix | 1 hour |
| Increased resource utilization | Monitor and tune | 2 hours |
| User complaints <10 per hour | Monitor | Ongoing |

---

## Pre-Rollback Checklist

### Before Any Rollback
- [ ] Confirm rollback trigger meets criteria above
- [ ] Notify on-call team in Slack #incidents
- [ ] Create incident ticket
- [ ] Start rollback timer
- [ ] Assign Incident Commander role

### Data Collection (Before Rollback)
```bash
# Capture current state
./scripts/rollback/capture_state.sh > /tmp/rollback_state_$(date +%s).log

# Key artifacts to collect:
- Current feature flag values
- Recent error logs (last 1000 lines)
- Database metrics
- Performance metrics snapshot
- User complaint count
```

---

## Rollback Procedures

## Procedure A: Emergency Traffic Rerouting

**Time to Execute**: 2-5 minutes
**Impact**: Immediate, all traffic to Phase 2 behavior
**Data Risk**: None

### Steps

1. **Reroute traffic to Phase 2**
   ```bash
   # Set canary percentage to 0
   bos flags set phase3_percentage=0 --confirm
   ```

2. **Verify traffic shift**
   ```bash
   # Confirm no Phase 3 traffic
   bos metrics get phase3_traffic_rate --expect=0

   # Check Phase 2 traffic recovery
   bos metrics get phase2_traffic_rate --expect>0
   ```

3. **Monitor for recovery**
   ```bash
   # Watch error rates drop
   bos metrics watch error_rate --interval=10s

   # Check latency recovery
   bos metrics watch p99_latency --interval=10s
   ```

### Success Criteria
- `phase3_traffic_rate = 0`
- `error_rate < 0.5%`
- `p99_latency < baseline * 1.2`

### If This Fails
Proceed to **Procedure B: Complete Feature Flag Disable**

---

## Procedure B: Complete Feature Flag Disable

**Time to Execute**: 3-8 minutes
**Impact**: All Phase 3 features disabled
**Data Risk**: None

### Steps

1. **Disable all Phase 3 feature flags**
   ```bash
   # Primary disable
   bos flags set phase3_enabled=false --confirm

   # Disable specific Phase 3 flags (defense in depth)
   bos flags set adaptive_freshness_enabled=false --confirm
   bos flags set semantic_indexing_enabled=false --confirm
   bos flags set crdt_sync_enabled=false --confirm
   ```

2. **Restart services to pick up flag changes**
   ```bash
   # Rolling restart of affected services
   bos restart --service=harvest-pipeline --rolling=true
   bos restart --service=semantic-search --rolling=true
   bos restart --service=crdt-synchronizer --rolling=true
   ```

3. **Verify flag propagation**
   ```bash
   # Check all instances
   bos flags verify --all-instances --flag=phase3_enabled --value=false
   ```

### Success Criteria
- All feature flags show `disabled`
- Service health checks passing
- No Phase 3 code paths executing

### If This Fails
Proceed to **Procedure C: Configuration Rollback**

---

## Procedure C: Configuration Rollback

**Time to Execute**: 5-15 minutes
**Impact**: Revert to previous configuration
**Data Risk**: None

### Steps

1. **Identify last stable configuration**
   ```bash
   # List recent config versions
   bos config list --limit=10

   # Select the last known good version
   LAST_GOOD=$(bos config list --limit=1 --before=$(date -d '2 days ago' +%s))
   ```

2. **Rollback configuration**
   ```bash
   # Apply previous config
   bos config rollback --version=$LAST_GOOD --confirm

   # Or manually set to Phase 2 defaults
   bos config set harvest.mode=legacy --confirm
   bos config set search.mode=keyword --confirm
   bos config set sync.mode=none --confirm
   ```

3. **Reload configuration**
   ```bash
   # Signal services to reload
   bos config reload --all-services

   # Or restart if reload not supported
   bos restart --all --rolling=true
   ```

### Success Criteria
- Configuration matches pre-Phase 3 state
- Services operating with Phase 2 behavior
- Metrics at baseline levels

### If This Fails
Proceed to **Procedure D: Code Rollback**

---

## Procedure D: Code Rollback

**Time to Execute**: 15-30 minutes
**Impact**: Deploy previous code version
**Data Risk**: None (code only)

### Steps

1. **Identify last stable release**
   ```bash
   # List recent deployments
   bos deploy list --limit=10

   # Get version hash of last stable release
   STABLE_VERSION=$(bos deploy list --limit=1 --status=success | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+')
   ```

2. **Execute rollback deployment**
   ```bash
   # Automated rollback
   ./scripts/rollback/disable_phase3.sh $STABLE_VERSION

   # Or manual rollback
   bos deploy rollback --version=$STABLE_VERSION --confirm
   ```

3. **Monitor deployment health**
   ```bash
   # Watch deployment progress
   bos deploy status --follow

   # Verify health after deployment
   bos health check --all
   ```

4. **Verify data migration status**
   ```bash
   # Check if any data migrations need reversal
   bos migration status --phase=3

   # Run reverse migrations if needed
   bos migration reverse --phase=3 --confirm
   ```

### Success Criteria
- Deployment successful across all instances
- All health checks passing
- Data integrity verified
- Performance at baseline

### If This Fails
Proceed to **Procedure E: Emergency Standby Activation**

---

## Procedure E: Emergency Standby Activation

**Time to Execute**: 10-20 minutes
**Impact**: Activate standby environment
**Data Risk**: Potential data loss (last sync point)

### WARNING
This is the most drastic rollback option. Only use when all other options fail and system stability is critical.

### Steps

1. **Assess standby readiness**
   ```bash
   # Check standby status
   bos standby status --environment=dr

   # Verify data sync lag
   bos standby lag --acceptable=5m
   ```

2. **Execute cutover to standby**
   ```bash
   # Update DNS to point to standby
   bos dns update --target=standby --confirm

   # Or update load balancer
   bos lb switch --pool=standby --confirm
   ```

3. **Verify standby operation**
   ```bash
   # Health check on standby
   bos health check --environment=dr

   # Monitor metrics
   bos metrics dashboard --environment=dr
   ```

4. **Pause production (optional)**
   ```bash
   # If standby not viable, pause to prevent further damage
   bos maintenance enable --reason="Emergency rollback"
   ```

### Success Criteria
- Traffic flowing to standby environment
- Services healthy on standby
- Data operations continuing

---

## Post-Rollback Actions

### Immediate (First Hour)
1. **Verify system stability**
   ```bash
   # Run health checks
   bos health check --all --detailed

   # Check error rates
   bos metrics get error_rate --last=1h
   ```

2. **Communicate status**
   - Update incident ticket with resolution
   - Post in Slack #incidents
   - Notify stakeholders if user-facing

3. **Preserve investigation data**
   ```bash
   # Save logs for analysis
   ./scripts/rollback/save_logs.sh /tmp/rollback_$(date +%s)
   ```

### Short-term (First 24 Hours)
1. **Root cause analysis**
   - Analyze logs from before rollback
   - Review metrics leading to incident
   - Identify specific failure mode

2. **Fix development**
   - Create fix branch
   - Implement and test fix
   - Create regression test

3. **Update documentation**
   - Document incident timeline
   - Update this runbook with lessons learned
   - Adjust deployment thresholds if needed

### Long-term (Week after)
1. **Postmortem meeting**
   - Schedule with all stakeholders
   - Create action items
   - Update runbooks and procedures

2. **Improvements**
   - Enhance monitoring
   - Add automated guards
   - Improve rollback automation

---

## Rollback Verification

### Health Check Commands

```bash
# Comprehensive health check
./scripts/rollback/verify_rollback.sh

# Individual checks
bos metrics get error_rate --expect<0.01
bos metrics get p99_latency --expect<200ms
bos metrics get throughput --expect>100
bos health check --service=harvest-pipeline
bos health check --service=semantic-search
bos health check --service=crdt-synchronizer
```

### Data Integrity Verification

```bash
# Verify fact graph integrity
python -m organs.D-Memory.organs.fact_graph verify --mode=phase2_compatible

# Check for orphaned Phase 3 data
python -m organs.D-Memory.organs.fact_graph cleanup --phase=3 --dry-run

# Verify harvest queue state
python -m organs.D-Execution.organs.harvest_scheduler verify --mode=legacy
```

---

## Rollback Script Quick Reference

| Script | Purpose | Usage |
|--------|---------|-------|
| `disable_phase3.sh` | Full rollback automation | `./disable_phase3.sh [version]` |
| `capture_state.sh` | Save current system state | `./capture_state.sh > state.log` |
| `verify_rollback.sh` | Verify rollback success | `./verify_rollback.sh` |
| `save_logs.sh` | Preserve incident logs | `./save_logs.sh /tmp/dir` |

---

## Contact Information

### Rollback Team
| Role | Name | Contact | Hours |
|------|------|---------|-------|
| Incident Commander | On-Call | @oncall | 24/7 |
| Engineering Lead | | @eng-lead | Business hours |
| DevOps Lead | | @devops-lead | 24/7 |
| Database Admin | | @dba | 24/7 |

### Escalation Path
1. On-Call Engineer
2. Engineering Manager
3. CTO
4. CEO (SEV-1 only)

---

## Change Log

| Date | Version | Changes | Author |
|------|---------|---------|--------|
| 2025-03-17 | 1.0 | Initial runbook | worker-4 |
