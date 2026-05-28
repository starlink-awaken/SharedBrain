#!/bin/bash
# 检查架构违规：微内核反向依赖器官层
# 任何 nucleus/Z-Microkernel/ 下的文件不得导入 orgs. 模块
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

# 只匹配实际导入语句，跳过注释和文档字符串
violations=$(grep -rnP \
  "(?:^[^\"'#]*importlib\.import_module\s*\(\s*[\"']organs\.D_|^\s*(?:from|import)\s+organs\.)" \
  "${PROJECT_ROOT}/nucleus/Z-Microkernel/" --include="*.py" 2>/dev/null || true)

if [ -n "$violations" ]; then
  echo "🔴 架构违规：微内核禁止引用器官层"
  echo "$violations"
  echo ""
  echo "修复方式："
  echo "  将器官导入替换为 DomainRegistry 查找："
  echo "  from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry"
  echo "  symbol = DomainRegistry.get_symbol(\"SomeSymbol\")"
  exit 1
fi

echo "✅ 架构检查通过"
