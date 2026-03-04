#!/bin/bash
# SharedBrain B-OS 快速测试脚本
# 用法：./bin/ops/run-tests.sh [--fast|--coverage|--e2e]

set -e

echo "🧪 SharedBrain B-OS 测试运行器"
echo "=============================="

# 参数解析
MODE="full"
if [[ "$1" == "--fast" ]]; then
    MODE="fast"
elif [[ "$1" == "--coverage" ]]; then
    MODE="coverage"
elif [[ "$1" == "--e2e" ]]; then
    MODE="e2e"
fi

case $MODE in
    fast)
        echo ""
        echo "⚡ 运行快速测试（仅单元测试）..."
        python3 -m pytest tests/unit/ -q --tb=no --timeout=30
        ;;

    coverage)
        echo ""
        echo "📊 运行测试并生成覆盖率报告..."
        python3 -m pytest tests/ \
            --cov=. \
            --cov-report=term-missing \
            --cov-fail-under=85 \
            -q \
            --tb=short \
            --timeout=60
        ;;

    e2e)
        echo ""
        echo "🔄 运行端到端测试..."
        python3 -m pytest tests/e2e/ tests/integration/ -v --tb=short --timeout=120
        ;;

    *)
        echo ""
        echo "🏃 运行完整测试套件..."
        python3 -m pytest tests/ -q --tb=short --timeout=60 --durations=10
        ;;
esac

echo ""
echo "✅ 测试完成!"
