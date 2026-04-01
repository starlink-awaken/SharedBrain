#!/usr/bin/env bash
# backup.sh — SharedBrain B-OS SQLite Hot Backup
#
# 使用 VACUUM INTO 实现零锁定热备份
# 支持多数据库，自动管理保留策略（默认保留最近 7 份）
#
# 用法：
#   ./bin/ops/backup.sh
#   BOS_DATA_DIR=/custom/data BACKUP_DIR=/custom/backups ./bin/ops/backup.sh
#
# 退出码：
#   0 - 全部备份成功
#   1 - 至少一个数据库备份失败

set -euo pipefail

# ─────────────────────────────────────────────
# 颜色定义
# ─────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

# ─────────────────────────────────────────────
# 日志函数
# ─────────────────────────────────────────────
log_info()    { echo -e "${CYAN}[$(date '+%H:%M:%S')]${RESET} $*"; }
log_success() { echo -e "${GREEN}[$(date '+%H:%M:%S')] ✅ $*${RESET}"; }
log_warn()    { echo -e "${YELLOW}[$(date '+%H:%M:%S')] ⚠️  $*${RESET}"; }
log_error()   { echo -e "${RED}[$(date '+%H:%M:%S')] ❌ $*${RESET}" >&2; }
log_header()  { echo -e "\n${BOLD}${CYAN}══════════════════════════════════════${RESET}"; echo -e "${BOLD}${CYAN}  $*${RESET}"; echo -e "${BOLD}${CYAN}══════════════════════════════════════${RESET}"; }

# ─────────────────────────────────────────────
# 环境变量配置
# ─────────────────────────────────────────────
# BOS_ROOT 自动检测：优先 env var，其次脚本所在目录往上两级
if [[ -z "${BOS_ROOT:-}" ]]; then
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    BOS_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
fi

BOS_DATA_DIR="${BOS_DATA_DIR:-${BOS_ROOT}/data}"
BACKUP_DIR="${BACKUP_DIR:-${BOS_ROOT}/backups}"
RETENTION_COUNT="${BACKUP_RETENTION:-7}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"

# ─────────────────────────────────────────────
# 依赖检查
# ─────────────────────────────────────────────
check_dependencies() {
    local missing=0
    for cmd in sqlite3 sha256sum find; do
        if ! command -v "$cmd" &>/dev/null; then
            # macOS 使用 shasum -a 256 替代 sha256sum
            if [[ "$cmd" == "sha256sum" ]] && command -v shasum &>/dev/null; then
                continue
            fi
            log_error "依赖缺失: $cmd"
            missing=1
        fi
    done
    [[ $missing -eq 0 ]] || { log_error "请安装缺失依赖后重试"; exit 1; }
}

# 跨平台 sha256
sha256_file() {
    local file="$1"
    if command -v sha256sum &>/dev/null; then
        sha256sum "$file"
    else
        shasum -a 256 "$file"
    fi
}

# ─────────────────────────────────────────────
# 单个数据库备份
# ─────────────────────────────────────────────
backup_single_db() {
    local db_path="$1"
    local db_name
    db_name="$(basename "${db_path%.db}")"
    local backup_path="${BACKUP_DIR}/${db_name}_${TIMESTAMP}.db"

    log_info "备份: ${db_path}"
    log_info "  → 目标: ${backup_path}"

    # 检查源数据库是否可读
    if [[ ! -r "$db_path" ]]; then
        log_error "无法读取数据库: ${db_path}"
        return 1
    fi

    # 检查源数据库完整性（快速检查）
    if ! sqlite3 "$db_path" "PRAGMA quick_check;" &>/dev/null; then
        log_warn "数据库完整性检查警告: ${db_path}，仍尝试备份..."
    fi

    # 使用 VACUUM INTO 热备份（不锁定主库，原子操作）
    if sqlite3 "$db_path" "VACUUM INTO '${backup_path}'" 2>/dev/null; then
        # 生成 SHA256 校验和
        sha256_file "$backup_path" > "${backup_path}.sha256"
        local checksum
        checksum="$(awk '{print $1}' "${backup_path}.sha256")"
        local size
        size="$(du -sh "$backup_path" 2>/dev/null | cut -f1)"

        log_success "${db_name}: 备份完成 (${size}, SHA256: ${checksum:0:16}...)"
        return 0
    else
        log_error "VACUUM INTO 失败: ${db_path}"
        # 清理可能存在的不完整备份文件
        [[ -f "$backup_path" ]] && rm -f "$backup_path"
        return 1
    fi
}

# ─────────────────────────────────────────────
# 清理旧备份（保留策略）
# ─────────────────────────────────────────────
prune_old_backups() {
    local db_name="$1"
    local pattern="${BACKUP_DIR}/${db_name}_*.db"

    # 获取按时间排序的备份列表（最旧在前）
    local backups
    mapfile -t backups < <(find "${BACKUP_DIR}" -maxdepth 1 -name "${db_name}_*.db" ! -name "*.sha256" -printf '%T@ %p\n' 2>/dev/null | sort -n | awk '{print $2}')

    local total="${#backups[@]}"
    if [[ $total -le $RETENTION_COUNT ]]; then
        return 0
    fi

    local to_delete=$(( total - RETENTION_COUNT ))
    log_info "  清理旧备份: 当前 ${total} 份，保留 ${RETENTION_COUNT} 份，删除 ${to_delete} 份"

    for (( i=0; i<to_delete; i++ )); do
        local old_file="${backups[$i]}"
        rm -f "$old_file" "${old_file}.sha256" 2>/dev/null || true
        log_info "  🗑  已删除: $(basename "$old_file")"
    done
}

# ─────────────────────────────────────────────
# macOS 兼容的 find -printf 替代方案
# ─────────────────────────────────────────────
prune_old_backups() {
    local db_name="$1"

    # 跨平台：使用 ls -t 排序
    local backups
    mapfile -t backups < <(ls -t "${BACKUP_DIR}/${db_name}_"*.db 2>/dev/null | grep -v '\.sha256$' || true)

    local total="${#backups[@]}"
    if [[ $total -le $RETENTION_COUNT ]]; then
        return 0
    fi

    local to_delete=$(( total - RETENTION_COUNT ))
    log_info "  清理旧备份: 当前 ${total} 份，保留 ${RETENTION_COUNT} 份，删除 ${to_delete} 份"

    # backups 按时间倒序（最新在前），删除末尾的旧文件
    for (( i=RETENTION_COUNT; i<total; i++ )); do
        local old_file="${backups[$i]}"
        rm -f "$old_file" "${old_file}.sha256" 2>/dev/null || true
        log_info "  🗑  已删除: $(basename "$old_file")"
    done
}

# ─────────────────────────────────────────────
# 主流程
# ─────────────────────────────────────────────
main() {
    log_header "SharedBrain B-OS SQLite 热备份"
    log_info "数据目录: ${BOS_DATA_DIR}"
    log_info "备份目录: ${BACKUP_DIR}"
    log_info "保留份数: ${RETENTION_COUNT}"
    log_info "时间戳:   ${TIMESTAMP}"

    check_dependencies

    # 创建备份目录
    mkdir -p "${BACKUP_DIR}"

    # 查找所有 .db 文件（递归，排除 .sha256 附属文件）
    local db_files=()
    while IFS= read -r -d '' db; do
        db_files+=("$db")
    done < <(find "${BOS_DATA_DIR}" -name "*.db" -not -name "*.sha256" -print0 2>/dev/null)

    if [[ ${#db_files[@]} -eq 0 ]]; then
        log_warn "在 ${BOS_DATA_DIR} 中未发现任何 .db 文件"
        exit 0
    fi

    log_info "发现 ${#db_files[@]} 个数据库文件\n"

    local success_count=0
    local fail_count=0

    for db_path in "${db_files[@]}"; do
        local db_name
        db_name="$(basename "${db_path%.db}")"

        if backup_single_db "$db_path"; then
            prune_old_backups "$db_name"
            (( success_count++ )) || true
        else
            (( fail_count++ )) || true
        fi
        echo ""
    done

    # 输出汇总
    log_header "备份完成汇总"
    log_info "备份目录: ${BACKUP_DIR}"
    log_success "成功: ${success_count} 个数据库"
    [[ $fail_count -gt 0 ]] && log_error "失败: ${fail_count} 个数据库"

    # 列出本次备份文件
    echo ""
    log_info "本次备份文件："
    find "${BACKUP_DIR}" -maxdepth 1 -name "*_${TIMESTAMP}.db" ! -name "*.sha256" 2>/dev/null | sort | while read -r f; do
        local sz
        sz="$(du -sh "$f" 2>/dev/null | cut -f1)"
        echo -e "  ${GREEN}●${RESET} $(basename "$f") (${sz})"
    done

    # 退出码
    if [[ $fail_count -gt 0 ]]; then
        log_error "备份任务部分失败 (${fail_count}/${#db_files[@]})"
        exit 1
    fi

    log_success "所有数据库备份成功 ✨"
    exit 0
}

main "$@"
