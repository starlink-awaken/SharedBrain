---
Status: ACTIVE
Version: 4.0.0
Owner: '@Worker-Antigravity'
Authority: README.md/INDEX.md
Created: 2026-02-15
Updated: 2026-02-23
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---

# 🧠 SharedBrain

> **"宪政化的个人 AI 基础设施 — 从认知延伸到数字物种"**

SharedBrain 是一个高度宪政化的数字生命系统。当前处于 **Epoch Beta (v4.0)** 阶段。

---

## 🧭 入口指引 (Navigation)

| 入口文件                                                    | 适用对象          | 核心内容                                                   |
| :---------------------------------------------------------- | :---------------- | :--------------------------------------------------------- |
| **[`SOUL.md`](./SOUL.md)**                                  | **AI Agents**     | **系统内核**：三观对齐、元规则、冷启动协议、生存法则。     |
| **[`METAX.md`](./METAX.md)**                                | **架构师/推演者** | **推演引擎**：DERIVATION (⊢) 逻辑、建模方法论、演化机制。  |
| **[`AGENTS.md`](./AGENTS.md)**                              | **开发者/Worker** | **系统黄页**：全量目录索引、命名规范、反模式、子系统地图。 |
| **[`GLOBAL_TODO.md`](./06-context/20-projects/todos/GLOBAL_TODO.md)** | **执行者/PM**     | **任务看板**：全局任务追踪、里程碑、依赖关系。             |
| **[`OPERATOR.md`](./OPERATOR.md)**                          | **工具端 (CLI)**  | **执行手册**：平台特定指令、工具链配置、物理映射。         |

---

## ⚡ 当前状态 (Quick Pulse)

- **核心阶段**: **Epoch Beta** (架构加固与确定性演化)
- **最新进展**: 10柱架构索引已通过 SSOT 聚合收敛，全量自动化文档治理已上线。
- **详细状态**: 参见 [`06-context/90-archives/releases/epoch-alpha-whitepaper.md`](./06-context/90-archives/releases/epoch-alpha-whitepaper.md)

---

## 🚀 快速启动 (Quick Start)

SharedBrain 现已通过 **Bun-Powered Sovereign Bridge** 驱动，提供毫秒级响应。

```bash
# 1. 唤醒并检查主权状态
./brain status

# 2. 物理纯净度扫描 (Cognitive Guardian)
./brain guardian

# 3. 语义检索 (90% Token Reduction)
./brain qmd search "architecture"

# 4. 执行精密脚本 (GBNF Validated)
./brain code --script "print('Hello')"

# 5. 启动主权中继
./brain relay start
```

---

## ⚙️ 配置管理 (Configuration Management)

SharedBrain 采用集中式配置管理，支持 YAML 文件配置和环境变量覆盖。

### 快速配置

**开箱即用**（无需额外配置）：

```python
from config_manager import get_config
config = get_config()  # 自动加载默认配置
```

**自定义配置**（创建 `system_config.yaml`）：

```yaml
pulsar:
  interval: 600 # 修改脉冲周期为 10 分钟
  timeout: 120

logging:
  level: DEBUG # 启用 DEBUG 日志
```

**环境变量覆盖**：

```bash
export SHAREDBRAIN_PULSAR_INTERVAL=600
export SHAREDBRAIN_LOGGING_LEVEL=DEBUG
```

### 核心配置项

| 配置项                             | 默认值 | 说明               |
| :--------------------------------- | :----- | :----------------- |
| `pulsar.interval`                  | 300    | 神经脉冲周期（秒） |
| `pulsar.timeout`                   | 60     | 脉冲超时（秒）     |
| `logging.level`                    | INFO   | 日志级别           |
| `performance.max_concurrent_tasks` | 5      | 最大并发任务数     |
| `memory.sync_interval`             | 5      | 内存同步间隔（秒） |

### 📖 详细文档

完整的配置说明请参考 [**CONFIGURATION.md**](./CONFIGURATION.md)：

- 7 个配置区域详细参考
- 所有环境变量命名规范
- ConfigManager API 文档
- 常见问题解答

---

## 🚀 开源文档体系 (Open Source Doc System)

> Meta-Reference: [RFC-20260217-006](./06-context/30-areas/rfc/active/rfc--open-source-documentation-system--20260217.md)

SharedBrain 现已支持标准开源风格文档：

- **README**: 本文件，系统门户。
- **CONTRIBUTING**: [协作指南](./CONTRIBUTING.md)，定义 RFC 和提交规范。
- **LICENSE**: [MIT 协议](./LICENSE)，定义权利边界。
- **Wiki**: [全景百科](./WIKI.md)，项目全景地图与核心索引。
- **Wiki (MkDocs)**: 运行 `mkdocs serve` 预览本地可视化文档。

---

## 🏛️ 十柱架构 (Ten-Pillar)

```
├── 00-origin/         # L-2 起源层 — 元愿景、宣言、身份
├── 01-philosophy/     # L-1 哲学层 — 12维度框架
├── 02-heaven/         # L0  天道层 — 三观、元规则 (SEALED)
├── 03-vision/         # L1  愿景层 — 使命、战略、路线图
├── 04-governance/     # L2  治理层 — 宪法、标准、协议
├── 05-actors/         # L3  角色层 — Board、Workers
├── 06-context/        # L3  上下文 — RFC、项目、会话
├── 07-memory/         # L4  记忆层 — 反馈、知识、状态
├── 08-infrastructure/ # L4  基建层 — Hive、系统
├── 09-output/         # L4  产出层 — 报告、归档
└── 10-support/        # L4  支持层 — 脚本、工具、模板
```

---

_最后更新: 2026-02-23 | 维护者: @Prime / @Worker-Gemini_
