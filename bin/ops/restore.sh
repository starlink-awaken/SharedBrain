#!/usr/bin/env bash
# restore.sh — SharedBrain B-OS SQLite Restore
#
# 从备份文件恢复 SQLite 数据库，含完整性校验和守护进程管理
#
# 用法：
#   ./bin/ops/restore.sh <backup_file.db>
#   ./bin/ops/restore.sh /path/to/backups/registry_20240315_143022.db
#
# 退出码：
#   0 - 恢复成功
#   1 - 恢复失败（参数错误/校验失败/数据库损坏）

set -euo pipefail

# ─────────────────────────────────────────────
# 颜色定义
# ─────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BLUE='\033[0;34m'
BOLD='\033[1m'
RESET='\033[0m'

log_info()    { echo -e "${CYAN}[$(date '+%H:%M:%S')]${RESET} $*"; }
log_success() { echo -e "${GREEN}[$(date '+%H:%M:%S')] ✅ $*${RESET}"; }
log_warn()    { echo -e "${YELLOW}[$(date '+%H:%M:%S')] ⚠️  $*${RESET}"; }
log_error()   { echo -e "${RED}[$(date '+%H:%M:%S')] ❌ $*${RESET}" >&2; }
log_step()    { echo -e "${BLUE}[$(date '+%H:%M:%S')] ▶  $*${RESET}"; }
log_header()  { echo -e "\n${BOLD}${CYAN}══════════════════════════════════════${RESET}"; echo -e "${BOLD}${CYAN}  $*${RESET}"; echo -e "${BOLD}${CYAN}══════════════════════════════════════${RESET}"; }

# ─────────────────────────────────────────────
# 环境变量配置
# ─────────────────────────────────────────────
if [[ -z "${BOS_ROOT:-}" ]]; then
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    BOS_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
fi

BOS_DATA_DIR="${BOS_DATA_DIR:-${BOS_ROOT}/data}"
BOS_CLI="${BOS_ROOT}/bos_cli"

# ─────────────────────────────────────────────
# 依赖检查
# ─────────────────────────────────────────────
check_dependencies() {
    for cmd in sqlite3; do
        command -v "$cmd" &>/dev/null || { log_error "依赖缺失: $cmd"; exit 1; }
    done
}

sha256_file() {
    local file="$1"
    if command -v sha256sum &>/dev/null; then
        sha256sum "$file" | awk '{print $1}'
    else
        shasum -a 256 "$file" | awk '{print $1}'
    fi
}

# ─────────────────────────────────────────────
# 参数验证
# ─────────────────────────────────────────────
validate_args() {
    if [[ $# -ne 1 ]]; then
        echo -e "${BOLD}用法:${RESET} $0 <backup_file.db>"
        echo ""
        echo "示例:"
        echo "  $0 backups/registry_20240315_143022.db"
        echo "  $0 /absolute/path/to/cognitive_20240315_120000.db"
        exit 1
    fi

    BACKUP_FILE="$(realpath "$1" 2>/dev/null || echo "$1")"

    if [[ ! -f "$BACKUP_FILE" ]]; then
        log_error "备份文件不存在: ${BACKUP_FILE}"
        exit 1
    fi

    if [[ "${BACKUP_FILE}" != *.db ]]; then
        log_error "备份文件必须是 .db 格式: ${BACKUP_FILE}"
        exit 1
    fi
}

# ─────────────────────────────────────────────
# SHA256 完整性校验
# ─────────────────────────────────────────────
verify_checksum() {
    local backup_file="$1"
    local checksum_file="${backup_file}.sha256"

    log_step "验证备份文件完整性..."

    if [[ ! -f "$checksum_file" ]]; then
        log_warn "未找到 SHA256 校验文件: ${checksum_file}"
        log_warn "跳过校验（建议：始终保留 .sha256 文件）"

        # 询问是否继续
        if [[ -t 0 ]]; then  # 仅在交互模式下询问
            read -r -p "$(echo -e "${YELLOW}是否继续恢复？[y/N]${RESET} ")" confirm
            [[ "$confirm" =~ ^[Yy]$ ]] || { log_info "用户取消操作"; exit 0; }
        else
            log_warn "非交互模式，跳过校验继续执行"
        fi
        return 0
    fi

    local expected_hash
    expected_hash="$(awk '{print $1}' "$checksum_file")"
    local actual_hash
    actual_hash="$(sha256_file "$backup_file")"

    if [[ "$expected_hash" == "$actual_hash" ]]; then
        log_success "SHA256 校验通过: ${actual_hash:0:16}..."
    else
        log_error "SHA256 校验失败！"
        log_error "  期望值: ${expected_hash}"
        log_error "  实际值: ${actual_hash}"
        log_error "备份文件可能已损坏，中止恢复"
        exit 1
    fi
}

# ─────────────────────────────────────────────
# SQLite 完整性检查
# ─────────────────────────────────────────────
check_db_integrity() {
    local db_file="$1"
    local label="${2:-数据库}"

    log_step "检查 ${label} 完整性: $(basename "$db_file")"

    local result
    result="$(sqlite3 "$db_file" "PRAGMA integrity_check;" 2>&1)"

    if [[ "$result" == "ok" ]]; then
        log_success "${label} 完整性检查通过"
        return 0
    else
        log_error "${label} 完整性检查失败:"
        echo "$result" | head -20 >&2
        return 1
    fi
}

# ─────────────────────────────────────────────
# 推断目标数据库路径
# ─────────────────────────────────────────────
resolve_target_db() {
    local backup_file="$1"
    local backup_name
    backup_name="$(basename "$backup_file")"

    # 从备份文件名提取原始 db 名：去掉时间戳后缀
    # 格式：{db_name}_{YYYYMMDD}_{HHMMSS}.db
    local db_base
    db_base="$(echo "$backup_name" | sed -E 's/_[0-9]{8}_[0-9]{6}\.db$//')"

    if [[ -z "$db_base" ]]; then
        log_error "无法从备份文件名解析数据库名: ${backup_name}"
        log_error "期望格式: {name}_{YYYYMMDD}_{HHMMSS}.db"
        exit 1
    fi

    # 搜索 data/ 目录下的对应 .db 文件
    local found_db
    found_db="$(find "${BOS_DATA_DIR}" -name "${db_base}.db" -not -path "*/backups/*" 2>/dev/null | head -1)"

    if [[ -n "$found_db" ]]; then
        echo "$found_db"
        return 0
    fi

    # 未找到现有文件，使用顶层 data/ 目录作为默认位置
    log_warn "未找到现有 ${db_base}.db，将恢复至: ${BOS_DATA_DIR}/${db_base}.db"
    echo "${BOS_DATA_DIR}/${db_base}.db"
}

# ─────────────────────────────────────────────
# 停止 BOS Daemon
# ─────────────────────────────────────────────
stop_bos_daemon() {
    log_step "停止 BOS Daemon..."

    # 方式1: 通过 bos CLI 优雅关闭
    if [[ -x "$BOS_CLI" ]]; then
        log_info "尝试通过 bos_cli 优雅关闭..."
        if "$BOS_CLI" stop 2>/dev/null; then
            log_success "BOS Daemon 已优雅关闭"
            sleep 2
            return 0
        fi
    fi

    # 方式2: 通过 Python 脚本关闭
    local run_bos="${BOS_ROOT}/bin/ops/run_bos.py"
    if [[ -f "$run_bos" ]]; then
        log_info "尝试通过 run_bos.py 关闭..."
        if python3 "$run_bos" stop 2>/dev/null; then
            log_success "BOS Daemon 已关闭"
            sleep 2
            return 0
        fi
    fi

    # 方式3: 查找并 kill 相关进程
    log_info "尝试通过进程信号关闭..."
    local pids
    pids="$(pgrep -f "bos_daemon\|run_bos\.py\|bos_monitor" 2>/dev/null || true)"

    if [[ -n "$pids" ]]; then
        log_info "发现 BOS 进程 PID: ${pids}"
        echo "$pids" | xargs kill -TERM 2>/dev/null || true

        # 等待最多 10 秒让进程优雅退出
        local waited=0
        while [[ $waited -lt 10 ]]; do
            if ! pgrep -f "bos_daemon\|run_bos\.py" &>/dev/null; then
                break
            fi
            sleep 1
            (( waited++ ))
        done

        # 若仍在运行，强制 kill
        if pgrep -f "bos_daemon\|run_bos\.py" &>/dev/null; then
            log_warn "进程未在 10s 内退出，发送 SIGKILL..."
            echo "$pids" | xargs kill -9 2>/dev/null || true
            sleep 1
        fi

        log_success "BOS 进程已停止"
    else
        log_info "未发现运行中的 BOS Daemon（跳过）"
    fi
}

# ─────────────────────────────────────────────
# 执行恢复
# ─────────────────────────────────────────────
perform_restore() {
    local backup_file="$1"
    local target_db="$2"

    log_step "开始恢复: $(basename "$backup_file") → $(basename "$target_db")"

    # 确保目标目录存在
    mkdir -p "$(dirname "$target_db")"

    # 创建原文件的安全备份（如果存在）
    if [[ -f "$target_db" ]]; then
        local safety_backup="${target_db}.pre-restore.$(date +%Y%m%d_%H%M%S)"
        log_info "创建原数据库安全备份: $(basename "$safety_backup")"
        cp "$target_db" "$safety_backup"
    fi

    # 复制备份文件到目标位置
    if cp "$backup_file" "$target_db"; then
        log_success "文件替换完成"
    else
        log_error "文件替换失败"
        # 尝试回滚
        if [[ -f "${target_db}.pre-restore."* ]] 2>/dev/null; then
            log_warn "尝试回滚到原始文件..."
            local safety_bak
            safety_bak="$(ls "${target_db}.pre-restore."* 2>/dev/null | tail -1)"
            [[ -n "$safety_bak" ]] && cp "$safety_bak" "$target_db"
        fi
        exit 1
    fi
}

# ─────────────────────────────────────────────
# 主流程
# ─────────────────────────────────────────────
main() {
    validate_args "$@"

    log_header "SharedBrain B-OS 数据库恢复"
    log_info "备份文件: ${BACKUP_FILE}"
    log_info "数据目录: ${BOS_DATA_DIR}"

    check_dependencies

    # Step 1: 校验备份文件完整性
    verify_checksum "$BACKUP_FILE"

    # Step 2: 验证备份文件本身的 SQLite 完整性
    check_db_integrity "$BACKUP_FILE" "备份文件"

    # Step 3: 推断目标数据库路径
    TARGET_DB="$(resolve_target_db "$BACKUP_FILE")"
    log_info "目标数据库: ${TARGET_DB}"

    # Step 4: 确认操作（交互模式）
    if [[ -f "$TARGET_DB" ]] && [[ -t 0 ]]; then
        echo ""
        log_warn "即将替换现有数据库: ${TARGET_DB}"
        read -r -p "$(echo -e "${YELLOW}确认继续？[y/N]${RESET} ")" confirm
        [[ "$confirm" =~ ^[Yy]$ ]] || { log_info "用户取消操作"; exit 0; }
    fi

    # Step 5: 停止 BOS Daemon
    stop_bos_daemon

    # Step 6: 执行恢复
    perform_restore "$BACKUP_FILE" "$TARGET_DB"

    # Step 7: 验证恢复后完整性
    if check_db_integrity "$TARGET_DB" "恢复后数据库"; then
        echo ""
        log_header "恢复成功"
        log_success "数据库已成功从备份恢复"
        log_info "  备份来源: ${BACKUP_FILE}"
        log_info "  恢复目标: ${TARGET_DB}"
        log_info "  数据库大小: $(du -sh "$TARGET_DB" 2>/dev/null | cut -f1)"
        echo ""
        log_info "💡 提示：请手动重启 BOS Daemon：./bin/ops/run_bos.py start"
    else
        log_error "恢复后数据库完整性检查失败！"
        log_error "请检查备份文件或联系管理员"
        exit 1
    fi
}

main "$@"
