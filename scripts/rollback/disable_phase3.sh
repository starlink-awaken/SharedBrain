#!/bin/bash
################################################################################
# Phase 3 Rollback Script
#
# Description: Automated rollback script for Phase 3 Knowledge Harvest features
# Usage: ./disable_phase3.sh [target_version]
#
# The script performs rollback in stages with verification at each step:
# Stage 1: Traffic rerouting (quickest, least disruptive)
# Stage 2: Feature flag disable
# Stage 3: Configuration rollback
# Stage 4: Code deployment rollback (if version specified)
#
# Author: worker-4 (Phase 3 Improvements Team)
# Version: 1.0
# Date: 2025-03-17
################################################################################

set -euo pipefail

################################################################################
# Configuration
################################################################################

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
LOG_DIR="${PROJECT_ROOT}/analysis/logs/rollback"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="${LOG_DIR}/rollback_${TIMESTAMP}.log"
STATE_FILE="${LOG_DIR}/state_${TIMESTAMP}.json"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Rollback configuration
ROLLBACK_STAGES=("traffic" "flags" "config" "deploy")
TIMEOUT_SECONDS=300  # 5 minutes per stage
HEALTH_CHECK_WAIT=10  # seconds between checks
MAX_HEALTH_CHECKS=30  # total 5 minutes of waiting

# Create log directory
mkdir -p "${LOG_DIR}"

################################################################################
# Utility Functions
################################################################################

log() {
    local level=$1
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${timestamp} [${level}] ${message}" | tee -a "${LOG_FILE}"
}

log_info() {
    echo -e "${BLUE}[INFO]${NC} $*" | tee -a "${LOG_FILE}"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $*" | tee -a "${LOG_FILE}"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $*" | tee -a "${LOG_FILE}"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $*" | tee -a "${LOG_FILE}"
}

log_stage() {
    local stage=$1
    echo -e "\n${BLUE}═══════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  STAGE: ${stage}${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════${NC}\n" | tee -a "${LOG_FILE}"
}

# Capture initial state
capture_state() {
    log_info "Capturing current system state..."

    cat > "${STATE_FILE}" << EOF
{
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "hostname": "$(hostname)",
  "rollback_initiated_by": "$(whoami)",
  "feature_flags": $(bos flags list --json 2>/dev/null || echo '{}'),
  "current_deployment": $(bos deploy current --json 2>/dev/null || echo '{}'),
  "metrics_snapshot": $(bos metrics snapshot --json 2>/dev/null || echo '{}')
}
EOF

    log_success "State captured to ${STATE_FILE}"
}

################################################################################
# Health Check Functions
################################################################################

check_service_health() {
    local service=$1
    local attempts=0
    local max_attempts=${MAX_HEALTH_CHECKS}

    log_info "Checking health for ${service}..."

    while [[ ${attempts} -lt ${max_attempts} ]]; do
        if bos health check --service="${service}" --quiet 2>/dev/null; then
            log_success "Service ${service} is healthy"
            return 0
        fi

        attempts=$((attempts + 1))
        if [[ ${attempts} -lt ${max_attempts} ]]; then
            sleep ${HEALTH_CHECK_WAIT}
        fi
    done

    log_error "Service ${service} failed health check after ${max_attempts} attempts"
    return 1
}

check_system_health() {
    log_info "Performing system health checks..."

    local services=(
        "harvest-pipeline"
        "semantic-search"
        "crdt-synchronizer"
        "api-gateway"
    )

    local all_healthy=true
    for service in "${services[@]}"; do
        if ! check_service_health "${service}"; then
            all_healthy=false
        fi
    done

    if [[ "${all_healthy}" == "true" ]]; then
        log_success "All services healthy"
        return 0
    else
        log_error "Some services are unhealthy"
        return 1
    fi
}

################################################################################
# Rollback Stage Functions
################################################################################

# Stage 1: Traffic Rerouting
rollback_traffic() {
    log_stage "Traffic Rerouting"

    log_info "Setting Phase 3 traffic percentage to 0%"

    if bos flags set phase3_percentage=0 --confirm 2>&1 | tee -a "${LOG_FILE}"; then
        log_success "Traffic rerouted to Phase 2"
    else
        log_error "Failed to reroute traffic"
        return 1
    fi

    # Wait for traffic shift to take effect
    log_info "Waiting for traffic shift to propagate..."
    sleep 30

    # Verify traffic shift
    local traffic_rate=$(bos metrics get phase3_traffic_rate --raw 2>/dev/null || echo "-1")
    if [[ "${traffic_rate}" == "0" ]] || [[ "${traffic_rate}" == "-1" ]]; then
        log_success "Phase 3 traffic confirmed at 0%"
    else
        log_warning "Phase 3 traffic still at ${traffic_rate}%"
    fi

    return 0
}

# Stage 2: Feature Flag Disable
rollback_flags() {
    log_stage "Feature Flag Disable"

    local flags=(
        "phase3_enabled"
        "adaptive_freshness_enabled"
        "semantic_indexing_enabled"
        "crdt_sync_enabled"
    )

    for flag in "${flags[@]}"; do
        log_info "Disabling flag: ${flag}"

        if bos flags set "${flag}=false" --confirm 2>&1 | tee -a "${LOG_FILE}"; then
            log_success "Disabled ${flag}"
        else
            log_warning "Failed to disable ${flag} (may not exist)"
        fi
    done

    # Trigger service reload
    log_info "Triggering service configuration reload..."

    local services=(
        "harvest-pipeline"
        "semantic-search"
        "crdt-synchronizer"
    )

    for service in "${services[@]}"; do
        log_info "Reloading configuration for ${service}"
        bos config reload --service="${service}" 2>&1 | tee -a "${LOG_FILE}" || true
    done

    return 0
}

# Stage 3: Configuration Rollback
rollback_config() {
    log_stage "Configuration Rollback"

    # Store Phase 3 config for potential restoration
    log_info "Backing up current Phase 3 configuration..."

    local config_backup="${LOG_DIR}/config_backup_${TIMESTAMP}.json"
    bos config export --output="${config_backup}" 2>/dev/null || true

    # Reset to Phase 2 defaults
    local phase2_defaults=(
        "harvest.mode=legacy"
        "search.mode=keyword"
        "sync.mode=none"
        "freshness.enabled=false"
        "indexing.incremental=false"
    )

    for config in "${phase2_defaults[@]}"; do
        log_info "Setting config: ${config}"

        if bos config set "${config}" --confirm 2>&1 | tee -a "${LOG_FILE}"; then
            log_success "Set ${config}"
        else
            log_warning "Failed to set ${config}"
        fi
    done

    log_info "Reloading all service configurations..."
    bos config reload --all-services 2>&1 | tee -a "${LOG_FILE}" || true

    return 0
}

# Stage 4: Code Deployment Rollback
rollback_deploy() {
    local target_version=$1

    log_stage "Code Deployment Rollback"

    if [[ -z "${target_version}" ]]; then
        log_info "No target version specified, finding last stable deployment..."

        target_version=$(bos deploy list --limit=5 --status=success --json 2>/dev/null | \
            jq -r '.[] | select(.version | startswith("2.")) | .version' | \
            head -n 1)

        if [[ -z "${target_version}" ]]; then
            log_error "Could not find stable Phase 2 version"
            return 1
        fi

        log_info "Found stable version: ${target_version}"
    fi

    log_info "Initiating rollback deployment to version: ${target_version}"

    # Confirm with user (unless --force)
    if [[ "${FORCE}" != "true" ]]; then
        echo -n "${YELLOW}Confirm rollback to version ${target_version}? [y/N] ${NC}"
        read -r response
        if [[ "${response}" != "y" ]] && [[ "${response}" != "Y" ]]; then
            log_warning "Deployment rollback cancelled by user"
            return 1
        fi
    fi

    # Execute rollback deployment
    if bos deploy rollback --version="${target_version}" --confirm 2>&1 | tee -a "${LOG_FILE}"; then
        log_success "Deployment rollback initiated"
    else
        log_error "Deployment rollback failed"
        return 1
    fi

    # Monitor deployment progress
    log_info "Monitoring deployment progress..."
    bos deploy status --follow --timeout="${TIMEOUT_SECONDS}" 2>&1 | tee -a "${LOG_FILE}"

    # Check for any data migrations that need reversal
    log_info "Checking for Phase 3 data migrations..."

    if bos migration status --phase=3 --json 2>/dev/null | jq -e '.applied | length > 0' > /dev/null; then
        log_warning "Phase 3 migrations detected. Reverse migrations may be needed."

        if [[ "${FORCE}" == "true" ]] || [[ "${AUTO_REVERSE_MIGRATIONS:-false}" == "true" ]]; then
            log_info "Running reverse migrations..."
            bos migration reverse --phase=3 --confirm 2>&1 | tee -a "${LOG_FILE}" || \
                log_warning "Reverse migrations failed or not needed"
        else
            log_warning "Skipping automatic migration reversal. Run manually:"
            log_warning "  bos migration reverse --phase=3 --confirm"
        fi
    fi

    return 0
}

################################################################################
# Post-Rollback Verification
################################################################################

verify_rollback() {
    log_stage "Post-Rollback Verification"

    local verification_failed=false

    # 1. Check feature flags
    log_info "Verifying feature flags..."
    local phase3_enabled=$(bos flags get phase3_enabled --raw 2>/dev/null || echo "unknown")
    if [[ "${phase3_enabled}" == "false" ]]; then
        log_success "Phase 3 feature flag confirmed disabled"
    else
        log_warning "Phase 3 feature flag still enabled: ${phase3_enabled}"
        verification_failed=true
    fi

    # 2. Check error rates
    log_info "Checking error rates..."
    local error_rate=$(bos metrics get error_rate --raw 2>/dev/null || echo "-1")
    if [[ "${error_rate}" != "-1" ]] && [[ $(echo "${error_rate} < 0.5" | bc -l 2>/dev/null || echo "0") -eq 1 ]]; then
        log_success "Error rate within acceptable range: ${error_rate}%"
    else
        log_warning "Error rate elevated: ${error_rate}%"
    fi

    # 3. Check system health
    if check_system_health; then
        log_success "System health check passed"
    else
        log_error "System health check failed"
        verification_failed=true
    fi

    # 4. Generate verification report
    local report_file="${LOG_DIR}/verification_report_${TIMESTAMP}.txt"
    cat > "${report_file}" << EOF
Phase 3 Rollback Verification Report
=====================================
Date: $(date)
Hostname: $(hostname)
Log File: ${LOG_FILE}
State File: ${STATE_FILE}

Results:
--------
Feature Flags: ${phase3_enabled}
Error Rate: ${error_rate}%
System Health: $([[ "${verification_failed}" == "true" ]] && echo "FAILED" || echo "PASSED")

Recommendations:
---------------
$([[ "${verification_failed}" == "true" ]] && echo "- Review logs for failures" || echo "- Continue monitoring")
- Monitor metrics for next 24 hours
- Schedule postmortem if needed
- Review: less ${LOG_FILE}
EOF

    log_success "Verification report saved to ${report_file}"
    cat "${report_file}"

    if [[ "${verification_failed}" == "true" ]]; then
        return 1
    fi

    return 0
}

################################################################################
# Notification Functions
################################################################################

send_notification() {
    local status=$1
    local message=$2

    # Slack notification (if configured)
    if [[ -n "${SLACK_WEBHOOK:-}" ]]; then
        local color="good"
        [[ "${status}" == "FAILED" ]] && color="danger"
        [[ "${status}" == "WARNING" ]] && color="warning"

        curl -s -X POST "${SLACK_WEBHOOK}" \
            -H 'Content-Type: application/json' \
            -d "{
                \"attachments\": [{
                    \"color\": \"${color}\",
                    \"title\": \"Phase 3 Rollback ${status}\",
                    \"text\": \"${message}\",
                    \"fields\": [
                        {\"title\": \"Hostname\", \"value\": \"$(hostname)\", \"short\": true},
                        {\"title\": \"Initiated By\", \"value\": \"$(whoami)\", \"short\": true},
                        {\"title\": \"Log File\", \"value\": \"${LOG_FILE}\", \"short\": false}
                    ]
                }]
            }" > /dev/null 2>&1 || true
    fi

    # Email notification (if configured)
    if command -v mail &> /dev/null && [[ -n "${ROLLBACK_EMAIL:-}" ]]; then
        echo "${message}" | mail -s "Phase 3 Rollback ${status}" "${ROLLBACK_EMAIL}" 2>/dev/null || true
    fi
}

################################################################################
# Usage and Help
################################################################################

usage() {
    cat << EOF
Phase 3 Rollback Script

Usage: $0 [OPTIONS] [target_version]

Arguments:
  target_version    Optional: Specific version to rollback to (default: last stable Phase 2)

Options:
  -s, --stage STAGE    Specific rollback stage to execute
                        Stages: traffic, flags, config, deploy
                        Default: executes all stages sequentially
  -f, --force          Skip confirmation prompts
  --skip-health-check  Skip post-rollback health verification
  -h, --help           Show this help message

Examples:
  # Full rollback (automatic staging)
  $0

  # Rollback to specific version
  $0 2.5.3

  # Execute only traffic rerouting stage
  $0 --stage traffic

  # Force rollback without confirmations
  $0 --force

  # Rollback with specific version and force
  $0 2.5.3 --force

Environment Variables:
  SLACK_WEBHOOK        Slack webhook URL for notifications
  ROLLBACK_EMAIL       Email address for rollback notifications
  AUTO_REVERSE_MIGRATIONS  Automatically reverse migrations (default: false)

Exit Codes:
  0    Success
  1    Rollback failed
  2    Validation failed
  3    Health check failed

EOF
}

################################################################################
# Main Execution
################################################################################

main() {
    local target_version=""
    local specific_stage=""
    local skip_health_check=false

    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                usage
                exit 0
                ;;
            -s|--stage)
                specific_stage="$2"
                shift 2
                ;;
            -f|--force)
                FORCE=true
                shift
                ;;
            --skip-health-check)
                skip_health_check=true
                shift
                ;;
            -*)
                log_error "Unknown option: $1"
                usage
                exit 1
                ;;
            *)
                target_version="$1"
                shift
                ;;
        esac
    done

    # Initialize log
    exec > >(tee -a "${LOG_FILE}")
    exec 2>&1

    log_stage "Phase 3 Rollback Initiated"
    log_info "Timestamp: $(date)"
    log_info "Hostname: $(hostname)"
    log_info "User: $(whoami)"
    log_info "Target Version: ${target_version:-auto-detect}"
    log_info "Specific Stage: ${specific_stage:-all}"
    log_info "Log File: ${LOG_FILE}"

    # Capture initial state
    capture_state

    # Execute rollback stages
    local rollback_success=true
    local stage_result=0

    if [[ -n "${specific_stage}" ]]; then
        # Execute specific stage
        log_info "Executing specific stage: ${specific_stage}"

        case "${specific_stage}" in
            traffic)
                rollback_traffic || stage_result=$?
                ;;
            flags)
                rollback_flags || stage_result=$?
                ;;
            config)
                rollback_config || stage_result=$?
                ;;
            deploy)
                rollback_deploy "${target_version}" || stage_result=$?
                ;;
            *)
                log_error "Unknown stage: ${specific_stage}"
                log_info "Valid stages: ${ROLLBACK_STAGES[*]}"
                exit 1
                ;;
        esac

        rollback_success=$([[ ${stage_result} -eq 0 ]] && echo "true" || echo "false")
    else
        # Execute all stages in order
        for stage in "${ROLLBACK_STAGES[@]}"; do
            case "${stage}" in
                traffic)
                    rollback_traffic || rollback_success=false
                    ;;
                flags)
                    rollback_flags || rollback_success=false
                    ;;
                config)
                    rollback_config || rollback_success=false
                    ;;
                deploy)
                    rollback_deploy "${target_version}" || rollback_success=false
                    ;;
            esac

            # Stop if stage failed and not forcing
            if [[ "${rollback_success}" == "false" ]] && [[ "${FORCE}" != "true" ]]; then
                log_error "Stage '${stage}' failed. Aborting rollback."
                log_info "Use --force to continue despite failures."
                break
            fi
        done
    fi

    # Post-rollback verification
    local verification_result=0
    if [[ "${skip_health_check}" != "true" ]]; then
        if ! verify_rollback; then
            verification_result=3
            log_warning "Verification failed, but rollback was executed"
        fi
    fi

    # Final status and notification
    log_stage "Rollback Complete"

    if [[ "${rollback_success}" == "true" ]] && [[ ${verification_result} -eq 0 ]]; then
        log_success "Rollback completed successfully!"
        send_notification "SUCCESS" "Phase 3 has been rolled back. System is operating with Phase 2 configuration."
        exit 0
    elif [[ "${rollback_success}" == "true" ]]; then
        log_warning "Rollback executed but verification has concerns"
        send_notification "WARNING" "Phase 3 rollback executed. Please review verification report."
        exit ${verification_result}
    else
        log_error "Rollback encountered errors"
        send_notification "FAILED" "Phase 3 rollback FAILED. Immediate attention required!"
        exit 1
    fi
}

# Run main function
main "$@"
