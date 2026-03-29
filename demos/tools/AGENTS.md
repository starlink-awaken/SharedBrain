---
Type: DomainNavigator
Layer: L2
Domain: demos/tools
Status: ACTIVE
Updated: 2026-03-26
Authority: 3
Keywords: [tools, runner, bootstrap, demo-tools]
---

# 🔧 demos/tools/ — Demo Tools

## 🗺️ 位置与职责

`demos/tools/` 存放 demo 运行器、流程串联器和公共辅助脚本。

这里的职责是：

- 统一启动 demo
- 串联多步演示流程
- 为 demo 产物提供可复用工具入口

不承担业务实现本身。

## 📁 路由表

| 文件 | 用途 | 何时使用 |
|------|------|---------|
| `run_all_demos.py` | 运行所有 demo | CI 验证或完整演示 |
| `run_phase4_demo.py` | Phase 4 演示 | 展示 Phase 4 功能 |
| `bootstrap.py` | 共享导入辅助 | 被其他 demo 导入 |
| `bos_demo.py` | B-OS 主演示 | 主要功能演示 |
| `governance_cockpit_demo_flow.py` | Governance cockpit flow runner | 把 bundle/manifest 串成一条可直接运行的 demo 流 |
| `governance_cockpit_demo_runner.py` | Governance cockpit demo runner | 一把产出 consumer overview + JSON + HTML summary |
| `run_all_demos.py` | 全量 demo runner | 现在包含 governance cockpit 内置验证 step |
| `DEMO_PACKAGE.md` | Demo 包说明 | 了解 demo 结构 |

## 使用方式

```bash
# 运行所有 demo
python3 demos/tools/run_all_demos.py
python3 demos/tools/run_all_demos.py --list
python3 demos/tools/run_all_demos.py --only governance-cockpit

# 运行 Phase 4 demo
python demos/tools/run_phase4_demo.py

# 运行 Governance Cockpit demo flow
python demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo
python demos/tools/governance_cockpit_demo_flow.py --task-id task-a /tmp/cockpit-demo
python demos/tools/governance_cockpit_demo_flow.py --json --task-id task-a /tmp/cockpit-demo

# 运行 Governance Cockpit demo runner
python demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo
python demos/tools/governance_cockpit_demo_runner.py --task-id task-a /tmp/cockpit-demo

# 运行单个 demo
python demos/01-quickstart/demo_01_system_boot.py
```

## ✍️ 操作规范

- 工具脚本优先负责串联流程，不复制底层业务逻辑
- 新增工具必须独立可运行，并写清 usage
- 如果消费 demo 产物，优先读取 manifest 或结构化文件，不反解析展示 HTML

## 🔗 依赖关系

- 依赖：`demos/AGENTS.md`
- 关联：`demos/examples/`
- 关联：`demos/README.md`
- 关联：`demos/tools/DEMO_PACKAGE.md`
- 可消费：`bin/bos_cli/` 生成的 cockpit bundle / manifest

## ✅ 验证与测试

```bash
python3 -m pytest demos/tests/ -q --override-ini="addopts="
ruff check demos/tools/
python3 organs/D-Logos/organs/context_compiler.py --validate demos/tools/AGENTS.md
```

## 📚 文档位置

- Demo 总览：`demos/README.md`
- Cockpit Flow / Runner：`demos/tools/governance_cockpit_demo_flow.py`、`demos/tools/governance_cockpit_demo_runner.py`
- Demo 包说明：`demos/tools/DEMO_PACKAGE.md`

## 🔄 如何更新本文件

- 新增工具时同步更新路由表
- 修改 demo 入口时同步更新使用方式
- 修改后运行 `context_compiler --validate demos/tools/AGENTS.md`
