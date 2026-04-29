---
Type: DomainNavigator
Layer: L1
Domain: config
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Compiled-From: [config/README.md]
Keywords: [config, environment, env, settings, secrets, feature-flags, deployment, roles, plugins]
---

# ⚙️ config/ — Configuration Domain Navigator

## ⚡ 快查

- 读取环境变量 → `.env`（不提交 secrets，用 `.env.example` 为模板）
- 修改部署配置 → `docs/deployment/` 或 `*.yaml`
- 修改 Feature Flag → `features.yaml` 或对应配置文件
- ⚠️ secrets 不可提交 git，必须在 `.gitignore` 中排除

## 🗺️ 位置与职责

> `config/` 管理 SharedBrain B-OS 的所有配置文件，采用"模板优先"策略：
> 模板（`templates/`）版本控制，环境配置（`env/`）不入库，
> 模式文件（`schemas/`）用于运行时验证。

**安全原则**：`env/` 目录下的文件**绝不提交**到版本控制（.gitignore 保护）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `templates/` | 配置模板（版本受控）| 新增配置项 / 查阅配置结构 |
| `env/` | 环境特定配置（**不入库**）| 本地 / 部署环境配置 |
| `schemas/` | JSON/YAML 校验模式 | 验证配置合法性 / 新增配置项时同步更新 |
| `roles/` | 角色定义文件（Markdown/YAML）— 原 `roles/` 根目录 P9 迁入 | 新增角色 / 修改现有角色约束 |
| `plugins/` | 插件实现示例（`docs/archive/legacy_20260428/examples/calculator/`, `docs/archive/legacy_20260428/examples/file_reader/`）— 原 `plugins/` 根目录 P9 迁入 | 新增插件示例 / 调试插件加载 |
| `cluster/` | 集群/多实例配置（`multi-instance.yaml`, `instances/`）— 原 `conf/` 目录合并至此 | 多实例部署配置 |
| `README.md` | 目录说明 | 配置使用入门 |

## ✍️ 操作规范

### 命名规范

| 位置 | 命名规则 | 示例 |
|------|---------|------|
| `templates/` | `{component}.yaml.template` 或 `{component}.json.template` | `app.yaml.template` |
| `env/` | `{environment}.yaml` 或 `{environment}.json` | `development.yaml`, `production.yaml` |
| `schemas/` | `{component}-schema.json` | `app-schema.json` |

### 配置创建流程

```bash
# 1. 从模板创建环境配置（标准流程）
cp config/templates/app.yaml.template config/env/development.yaml

# 2. 按需修改 config/env/development.yaml（本地敏感值）

# 3. 用 schema 验证配置（如有对应 schema）
python3 -c "
import json, yaml
schema = json.load(open('config/schemas/app-schema.json'))
config = yaml.safe_load(open('config/env/development.yaml'))
# validate(config, schema)
print('Config valid')
"
```

### 🚨 安全约束

- ❌ **绝不提交** `config/env/` 下的实际配置文件（含密码、API Key、密钥）
- ❌ **绝不在 templates 中硬编码** 真实密钥（使用占位符：`${SECRET_KEY}`, `<YOUR_VALUE>`）
- ✅ `templates/` 只包含**占位符**和注释，可以安全入库
- ✅ 新增配置项时**先更新 template**，再更新 schema，最后更新本地 env 文件
- ✅ 敏感配置使用环境变量注入（`os.environ.get('SECRET_KEY')`）

### 新增配置项流程

1. 在 `templates/` 中添加带注释的占位符
2. 更新 `schemas/` 对应 schema（新增字段的类型 / 约束）
3. 更新本地 `env/` 配置（非提交内容）
4. 在 `config/README.md` 中记录新配置项说明

### 约束

- `schemas/` 变更需向后兼容（或同步更新所有 `templates/`）
- 部署前必须用 schema 验证 `env/` 配置
- 不在 `config/` 存放非配置文件（代码、文档应放其他目录）

## 🔗 依赖关系

- **被加载**：`nucleus/`, `organs/` 各模块在启动时读取 `config/env/`
- **被测试**：`tests/unit/config/`（如有）验证配置加载逻辑
- **关联**：`docs/40-operations/`（部署文档引用配置说明）

## ✅ 验证与测试

```bash
# 检查 env/ 中的文件未意外入库
git status config/env/ 2>/dev/null && echo "⚠️  env/ files should NOT be staged"

# 检查 .gitignore 覆盖 env/ 目录
grep "config/env" .gitignore 2>/dev/null || echo "⚠️  config/env/ not in .gitignore"

# 验证 templates 不含真实密钥（检查常见模式）
grep -r "password\s*=\s*[^$<{\"']" config/templates/ 2>/dev/null \
  && echo "⚠️  Possible hardcoded secret in templates"

# 列出当前模板
ls config/templates/

# 列出 schemas
ls config/schemas/
```

## 📚 文档位置

- **配置使用指南**：`config/README.md`
- **运维部署**：`docs/40-operations/`（包含生产环境配置说明）
- **技术标准**：`docs/50-reference/standards/`

## 🔄 如何更新本文件

新增配置项时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate config/AGENTS.md`
