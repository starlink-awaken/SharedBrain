---
Type: DomainNavigator
Layer: L1
Domain: tools
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [tools, quality, architecture, refactoring, security, devtools, governance]
---

# 🧰 tools — 跨仓库治理 / 质量工具

## ⚡ 快查

- 跑代码质量看板 → `python3 tools/quality_dashboard.py`
- 检查导入边界 → `python3 tools/architecture/check_imports.py`
- 自动重构小工具 → `python3 tools/refactoring/auto_fix.py`
- 扫描危险代码模式 → `python3 tools/security/scan_dangerous_patterns.py`

## 🗺️ 位置与职责

> `tools/` 收纳**跨仓库**、与具体业务无关的治理/质量/重构小工具。它们是 standalone Python 脚本，可被本地 dev、CI、`bin/bos dev` 调用。
>
> 与 `bin/`（用户 CLI）、`scripts/devtools/`（一次性 dev helper）、`bin/devtools/`（治理工具）的边界：
> - **`bin/`**：面向最终用户的 CLI（`bos`, `bos dev`, `bos monitor`）
> - **`bin/devtools/`**：CLI 子命令的实现细节
> - **`scripts/devtools/`**：scripts/ 历史路径上的少量 dev helper（如 `audit_docs.py`）
> - **`tools/`**：可独立运行的 *跨仓库* 治理工具（不属于任何 organ，不绑定 CLI）

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `quality_dashboard.py` | 代码质量综合看板（覆盖率 / lint / 重复度） | 评估整体代码质量 |
| `architecture/check_imports.py` | 静态导入边界检查（layer arrow） | 校验跨层依赖违规 |
| `refactoring/auto_fix.py` | 自动重构辅助（小范围模式替换） | 批量改名 / 简单重构 |
| `security/scan_dangerous_patterns.py` | 危险代码模式扫描（eval、shell=True 等） | 安全审计 |

## ✍️ 操作规范

### 命名规范

- 顶层：`<topic>_<verb>.py`（如 `quality_dashboard.py`）或按主题分目录
- 子目录：按治理主题归类（`architecture/` `refactoring/` `security/`）
- 每个 `.py` 必须含 docstring 说明用途

### 约束

- **standalone**：每个工具应该 `python3 tools/<path>` 可直接跑，**不依赖** `bin/bos` 自举
- **不写业务逻辑**：业务能力归 organ；`tools/` 只做横向治理/检查
- **依赖方向**：可以 `import` 标准库 + 项目源码用于静态分析，但**不要**触发 organ 运行时启动
- 推荐为新工具加 frontmatter（保持与项目其他 `.py` 一致）

## 🔗 依赖关系

- **依赖于**：标准库；可静态分析项目源
- **被依赖于**：CI 流水线、`bin/bos dev` 子命令、本地 dev 手动调用
- **对外接口**：`python3 tools/<path>` 命令行入口

## ✅ 验证与测试

```bash
# 单工具冒烟
python3 tools/quality_dashboard.py --help
python3 tools/architecture/check_imports.py --help
python3 tools/security/scan_dangerous_patterns.py --help

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check tools/ 2>&1 | grep -v E902
```

## 📚 文档位置

- CLI 总线：`bin/AGENTS.md`
- 治理子命令：`bin/devtools/`（实现）+ `bin/bos dev` 入口
- Architecture：根 `AGENTS.md` 与 `docs/20-architecture/`

## 🔄 如何更新本文件

- 新增工具 → 同步加到路由表（顶层或对应子目录）
- 移除工具 → 同步从路由表删除
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate tools/AGENTS.md`
