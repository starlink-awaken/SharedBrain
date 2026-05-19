---
name: soul-possession
description: SOUL 附身技能 - 当进入项目时自动加载 docs/archive/root_cleanup_20260428/SOUL.md，完成 BOS 附身操作，成为 BOS 对外操作窗口。
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---

# Soul Possession - SOUL 附身技能

一键附身，成为 BOS 对外操作窗口。

## 快速开始

```bash
# 一键附身（推荐！）
./bin/possess

# 或指定角色
./bin/possess analyst

# 使用 bos 命令
./bin/bos possess config/roles/analyst.yaml
```

## 角色管理 CLI

使用 `bos roles` 命令管理数字分身角色：

| 命令 | 说明 |
|------|------|
| `./bin/bos roles list` | 列出所有可用角色 |
| `./bin/bos roles info <role_id>` | 查看角色详细信息 |
| `./bin/bos roles create <role_id>` | 创建新角色 |
| `./bin/bos roles delete <role_id>` | 删除角色 |
| `./bin/bos roles possess <role_id>` | 附身指定角色 |

## 角色创建示例

```bash
# 创建新角色
./bin/bos roles create my_role --name "我的角色" --persona "角色描述" --level 1 --eu-budget 1000

# 查看角色列表
./bin/bos roles list

# 查看角色详情
./bin/bos roles info my_role

# 附身该角色
./bin/possess my_role
# 或
./bin/bos roles possess my_role
```

## 角色配置文件

角色定义在 `config/roles/` 目录下，支持 `.md` 和 `.yaml` 格式：

```yaml
---
role_id: my_role
version: "1.0.0"
persona: "角色描述"
specialty: ["python", "web"]
capabilities:
  - bos_uri_routing
  - knowledge_graph
constraints:
  - obey_sovereign_contract
eu_budget: 1000
---

# 角色详情

这是我的数字分身角色配置。
```

## 附身成功输出

```
🎭 [Possession] Possessed role: analyst
🔑 Session ID: xxx-xxx-xxx

╭────────────────────────── 🧠 Role Active: analyst ───────────────────────────╮
│ Capabilities:                                                                │
│   • bos_uri_routing                                                          │
│   • knowledge_graph                                                          │
│   • memory_access                                                           │
```

## 故障排查

| 问题 | 解决 |
|------|------|
| Permission denied | `chmod +x bin/possess` |
| python not found | 使用 `python3` |
| 角色找不到 | 用 `bos roles list` 检查角色是否存在 |

## 原理

1. 检测项目根目录
2. 查找角色配置 (`config/roles/*.md` 或 `*.yaml`)
3. 加载 docs/archive/root_cleanup_20260428/SOUL.md（如果存在）
4. 执行 bos possess 完成附身
