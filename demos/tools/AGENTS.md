---
Type: DomainNavigator
Layer: L2
Domain: demos/tools
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Keywords: [tools, runner, bootstrap, demo-tools]
---

# 🔧 demos/tools/ — Demo Tools

## 📁 路由表

| 文件 | 用途 | 何时使用 |
|------|------|---------|
| `run_all_demos.py` | 运行所有 demo | CI 验证或完整演示 |
| `run_phase4_demo.py` | Phase 4 演示 | 展示 Phase 4 功能 |
| `bootstrap.py` | 共享导入辅助 | 被其他 demo 导入 |
| `bos_demo.py` | B-OS 主演示 | 主要功能演示 |
| `DEMO_PACKAGE.md` | Demo 包说明 | 了解 demo 结构 |

## 使用方式

```bash
# 运行所有 demo
python demos/tools/run_all_demos.py

# 运行 Phase 4 demo
python demos/tools/run_phase4_demo.py

# 运行单个 demo
python demos/01-quickstart/demo_01_system_boot.py
```
