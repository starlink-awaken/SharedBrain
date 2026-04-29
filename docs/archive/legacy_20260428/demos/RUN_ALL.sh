#!/bin/bash
# SharedBrain B-OS Demo 一键运行脚本
# 用法：./RUN_ALL.sh [--level 1-5] [--all] [--clean] [--health] [--list] [--only <step>]
# 说明：governance cockpit 内置验证 step 已并入 python docs/archive/legacy_20260428/demos/tools/run_all_demos.py，可通过 --list / --only 透传

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

print_header() {
    echo ""
    echo "============================================================"
    echo "  $1"
    echo "============================================================"
    echo ""
}

run_demo() {
    local demo_path="$1"
    local demo_name=$(basename "$demo_path")
    log_info "运行：$demo_name"
    if python3 "$demo_path" 2>&1; then
        log_success "完成：$demo_name"
        return 0
    else
        log_error "失败：$demo_name"
        return 1
    fi
}

cleanup() {
    log_info "清理临时文件..."
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    log_success "清理完成"
}

health_check() {
    log_info "运行健康检查..."

    if python3 --version | grep -q "3.1[0-9]"; then
        log_success "Python 版本正确"
    else
        log_error "Python 版本不正确 (需要 3.10+)"
        return 1
    fi

    if python3 -c "import pytest" 2>/dev/null; then
        log_success "依赖已安装"
    else
        log_warning "依赖未完全安装，运行：pip install -r requirements.txt"
    fi

    required_dirs=("01-quickstart" "02-core-scenarios" "03-advanced" "04-integration" "05-benchmark")
    for dir in "${required_dirs[@]}"; do
        if [ -d "$dir" ]; then
            log_success "目录存在：$dir"
        else
            log_error "目录缺失：$dir"
            return 1
        fi
    done

    log_success "健康检查通过"
    return 0
}

main() {
    print_header "🚀 SharedBrain B-OS Demo 运行器"
    log_info "提示：统一 Python runner 现在包含 governance cockpit 内置验证 step"
    log_info "如需跑包含 cockpit step 的统一套件，请使用：python docs/archive/legacy_20260428/demos/tools/run_all_demos.py"

    LEVEL=""
    RUN_ALL=false
    DO_CLEAN=false
    DO_HEALTH=false
    LIST_ONLY=false
    ONLY_STEP=""

    while [[ $# -gt 0 ]]; do
        case $1 in
            --level) LEVEL="$2"; shift 2 ;;
            --all) RUN_ALL=true; shift ;;
            --clean) DO_CLEAN=true; shift ;;
            --health) DO_HEALTH=true; shift ;;
            --list) LIST_ONLY=true; shift ;;
            --only) ONLY_STEP="$2"; shift 2 ;;
            *) echo "未知参数：$1"; exit 1 ;;
        esac
    done

    if [ "$LIST_ONLY" = true ]; then
        python3 tools/run_all_demos.py --list
        exit $?
    fi

    if [ -n "$ONLY_STEP" ]; then
        python3 tools/run_all_demos.py --only "$ONLY_STEP"
        exit $?
    fi

    if [ "$DO_HEALTH" = true ]; then
        health_check
        exit $?
    fi

    [ "$DO_CLEAN" = true ] && cleanup

    FAILED=0
    PASSED=0

    if [ "$RUN_ALL" = true ]; then
        for level_dir in 01-quickstart 02-core-scenarios 03-advanced 04-integration 05-benchmark; do
            if [ -d "$level_dir" ]; then
                log_info "运行级别：$level_dir"
                for demo in "$level_dir"/demo_*.py; do
                    [ -f "$demo" ] && { run_demo "$demo" && ((PASSED++)) || ((FAILED++)); }
                done
            fi
        done
    elif [ -n "$LEVEL" ]; then
        case $LEVEL in
            1) level_dir="01-quickstart" ;;
            2) level_dir="02-core-scenarios" ;;
            3) level_dir="03-advanced" ;;
            4) level_dir="04-integration" ;;
            5) level_dir="05-benchmark" ;;
            *) log_error "无效级别：$LEVEL"; exit 1 ;;
        esac

        if [ -d "$level_dir" ]; then
            log_info "运行级别：$level_dir"
            for demo in "$level_dir"/demo_*.py; do
                [ -f "$demo" ] && { run_demo "$demo" && ((PASSED++)) || ((FAILED++)); }
            done
        else
            log_error "目录不存在：$level_dir"
            exit 1
        fi
    else
        log_info "运行快速开始 Demo..."
        for demo in 01-quickstart/demo_*.py; do
            [ -f "$demo" ] && { run_demo "$demo" && ((PASSED++)) || ((FAILED++)); }
        done
    fi

    print_header "📊 运行总结"
    echo "  通过：$PASSED"
    echo "  失败：$FAILED"

    [ $FAILED -gt 0 ] && { log_error "有 $FAILED 个 Demo 失败"; exit 1; }
    log_success "所有 Demo 运行成功!"
}

main "$@"
