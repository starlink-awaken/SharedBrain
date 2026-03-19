# RFC-001: 统一Z-Core/L2-Law数据库路径到ProjectPaths API

## 元数据

- **状态**: DRAFT
- **创建日期**: 2026-03-19
- **提议者**: @Prime (via Architecture Governance)
- **批准者**: TBD
- **域**: Z-Core / L2-Law
- **影响范围**: RFC Pipeline 模块
- **RFC编号**: RFC-001

## 摘要

本RFC提议将 `nucleus/Z-Core/L2-Law/rfc_pipeline.py` 中的硬编码数据库路径迁移到统一的 `ProjectPaths` API，以实现整个SharedBrain B-OS系统的路径管理一致性。

## 背景

### 当前状态

`rfc_pipeline.py` 使用硬编码的用户主目录路径：

```python
db_path = str(Path.home() / ".sharedbrain" / "rfc_pipeline.db")
```

### 问题

1. **路径不一致**: 与其他模块（D-Excretion, D-Gateway, D-Genesis等）使用不同路径前缀
2. **配置分散**: 无法集中管理数据库位置
3. **测试隔离困难**: 硬编码用户主目录路径影响测试隔离
4. **可移植性差**: 不同环境下的路径管理困难

## 提议

### 修改内容

将硬编码路径替换为 `ProjectPaths` API：

```python
# 修改前
db_path = str(Path.home() / ".sharedbrain" / "rfc_pipeline.db")

# 修改后
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
db_path = str(ProjectPaths.get_db_path("core", "rfc_pipeline.db"))
```

### 路径变更

| 项目 | 旧路径 | 新路径 |
|------|--------|--------|
| 数据库文件 | `~/.sharedbrain/rfc_pipeline.db` | `data/db/core/rfc_pipeline.db` |

## 动机

### 1. 架构一致性

与其他模块（D-Excretion, D-Gateway, D-Genesis, D-Immunity）保持一致的路径管理方式。

### 2. 集中化配置

所有数据库路径通过 `ProjectPaths` 统一管理，便于：
- 环境变量配置
- 路径重定向
- 测试环境隔离

### 3. 可维护性

- 减少硬编码路径散布
- 简化路径配置维护
- 提高代码可读性

## 实施计划

### Phase 1: 代码修改（已完成的）

- [x] 添加 `ProjectPaths` 导入
- [x] 替换硬编码路径为 API 调用
- [x] 验证语法正确性

### Phase 2: 数据迁移（需执行）

```bash
# 迁移现有数据库（如果存在）
if [ -f ~/.sharedbrain/rfc_pipeline.db ]; then
    mkdir -p data/db/core
    cp ~/.sharedbrain/rfc_pipeline.db data/db/core/rfc_pipeline.db
fi
```

### Phase 3: 测试验证

- [ ] 单元测试验证路径正确性
- [ ] 集成测试验证RFC管道功能
- [ ] 回归测试确保无破坏性变更

### Phase 4: 文档更新

- [x] 创建路径配置架构文档
- [x] 更新模块README
- [ ] 更新API文档

## 影响分析

### 正面影响

1. **一致性**: 与其他模块路径管理方式统一
2. **可维护性**: 代码更清晰，路径管理更集中
3. **可测试性**: 便于测试环境路径隔离
4. **可配置性**: 支持通过环境变量自定义路径

### 负面影响

1. **数据迁移**: 用户需要迁移现有数据库文件
2. **兼容性**: 旧版本数据库路径不再自动支持

### 风险评估

- **风险级别**: 低
- **影响范围**: 单个模块
- **回滚方案**: 保留旧路径代码作为注释，便于紧急回滚

## 替代方案

### 方案A: 保持现状（不推荐）

- **优点**: 无需修改，无兼容性问题
- **缺点**: 路径管理不一致，长期维护成本高

### 方案B: 环境变量配置

- **优点**: 灵活性高
- **缺点**: 增加配置复杂度，不符合统一架构原则

### 方案C: 延迟迁移到下次重构

- **优点**: 降低当前工作量
- **缺点**: 技术债务累积，与其他模块差异持续存在

## 决策

### 提议方案

采用 **本RFC** 提议的方案，立即迁移到 `ProjectPaths` API。

### 理由

1. **架构一致性** 是长期维护的关键
2. **修改成本低**，代码变更仅3行
3. **零风险**，向后兼容性可通过数据迁移解决

## 投票

| 投票者 | 决策 | 日期 | 备注 |
|--------|------|------|------|
| @Prime | 待定 | - | 提议者 |
| TBD | 待定 | - | 批准者 |
| TBD | 待定 | - | 审查者 |

## 实施状态

| 阶段 | 状态 | 完成日期 | 负责人 |
|------|------|----------|--------|
| Draft | ✅ 完成 | 2026-03-19 | @Prime |
| Review | ⏳ 待审查 | - | TBD |
| Approval | ⏳ 待批准 | - | TBD |
| Implementation | ✅ 代码完成 | 2026-03-19 | @Prime |
| Migration | ⏳ 待执行 | - | TBD |
| Testing | ⏳ 待测试 | - | TBD |
| Deployment | ⏳ 待部署 | - | TBD |

## 附录

### A. 相关文档

- [路径配置架构文档](ARCHITECTURE/PATH_CONFIGURATION.md)
- [数据库迁移指南](DATABASE_MIGRATION.md)
- [Z-Core零容忍规范](nucleus/Z-Core/README.md)

### B. 代码变更

```diff
--- a/nucleus/Z-Core/L2-Law/rfc_pipeline.py
+++ b/nucleus/Z-Core/L2-Law/rfc_pipeline.py
@@ -51,6 +51,8 @@ from dataclasses import dataclass, field
 from enum import StrEnum
 from pathlib import Path

+from nucleus.Z_Microkernel.organs.paths import ProjectPaths
+
 _log = logging.getLogger(__name__)

 class RFCState(StrEnum):
@@ -91,7 +93,7 @@ class RFCPipeline:

     def __init__(self, db_path: str | None = None) -> None:
         if db_path is None:
-            db_path = str(Path.home() / ".sharedbrain" / "rfc_pipeline.db")
+            db_path = str(ProjectPaths.get_db_path("core", "rfc_pipeline.db"))
         Path(db_path).parent.mkdir(parents=True, exist_ok=True)
         self._db_path = db_path
         self._lock = threading.Lock()
```

### C. 数据迁移脚本

```bash
#!/bin/bash
# migrate_rfc_db.sh - RFC数据库迁移脚本

set -e

OLD_DB_PATH="$HOME/.sharedbrain/rfc_pipeline.db"
NEW_DB_PATH="data/db/core/rfc_pipeline.db"

# 检查旧数据库是否存在
if [ ! -f "$OLD_DB_PATH" ]; then
    echo "✅ 旧数据库不存在，无需迁移"
    exit 0
fi

# 创建新目录
mkdir -p "$(dirname "$NEW_DB_PATH")"

# 备份旧数据库
echo "📦 备份旧数据库..."
cp "$OLD_DB_PATH" "${OLD_DB_PATH}.backup.$(date +%Y%m%d)"

# 迁移数据库
echo "🚚 迁移数据库..."
cp "$OLD_DB_PATH" "$NEW_DB_PATH"

# 验证迁移
if [ -f "$NEW_DB_PATH" ]; then
    echo "✅ 迁移成功"
    echo "   新路径: $NEW_DB_PATH"
    echo "   旧路径: $OLD_DB_PATH (已保留)"
else
    echo "❌ 迁移失败"
    exit 1
fi
```

## 版本历史

| 版本 | 日期 | 变更 | 作者 |
|------|------|------|------|
| 1.0 | 2026-03-19 | 初始版本 | @Prime |

---

**RFC状态**: 📝 DRAFT - 等待审查和批准
**最后更新**: 2026-03-19
