---
Type: Framework
Status: ACTIVE
Version: 2.2.0
Owner: '@Prime'
Layer: L1-Intent
Constraint: "[!!] 这是 B-OS 核心算力架构文档，任何修改必须经过架构评审"
Summary: "B-OS 全域算力供应链模型 (HCSM) - 利维坦 30+ 资源大一统框架"
Tags:
- intent
- strategy
- vision
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
---

# 🕸️ B-OS 全域算力框架 (HRAM v2.2)
## 0. 形式化摘要 ≝

```logic
Intent ≡ Vision + Strategy + Roadmap
Evolution ≡ Phase1(Anchoring) → Phase2(Scaling) → Phase3(Symbiosis)
Authority ≡ Z-Core/L0-Genome/rules/R0-ACT-SYS-PH01-01_worldview.md
```



## 1. 供应链三层拓扑 (The Triple-Layer Topology)

B-OS 将所有计算资源解构为以下三个物理/逻辑层：

### 🟢 顶层：突触通道 (Synapse Layer) — "如何接入"
- **定义**: 负责物理调用的驱动程序。
- **分类**:
  - `Native-API`: 直接通过 HTTP/SDK 调用 (如 Vertex-AI)。
  - `Agent-CLI`: 通过后台 Worker 封装的第三方命令行工具 (如 claude-cli, droid, trae)。
  - `Local-Runner`: 本地常驻服务 (如 Ollama, Docker)。
  - `Aggregator-Proxy`: 资源聚合与切换中枢 (如 cc-switch, antigravity)。
  - `IDE-Native`: 深度集成在编辑器内的 AI 通道 (如 Trae Chat, WebStorm AI)。
- **核心职能**: 负责 I/O 翻译、EU 计费、物理沙盒隔离。

### 🟡 中层：供应物流 (Provider Layer) — "成本与限额"
- **定义**: 资源的来源与调度约束。
- **关键元数据**:
  - `Cost_Weight`: 能量密度 (免费=0.0, 订阅=0.1, 昂贵=5.0+)。
  - `Quota_Monitor`: 额度水位 (由 ResourceTelemetry 实时解析)。
  - `Latency_P50`: 物理延迟。
- **示例**: Anthropic 官方, OpenAI 代理, 薅羊毛聚合商, 本地 GPU。

### 🔴 底层：智力本质 (Model Essence Layer) — "智商与特长"
- **定义**: 最终执行任务的逻辑核。
- **能力分级 (IQ Levels)**:
  - `IQ 9-10`: 架构设计、复杂 Debug、战略规划 (o3, Sonnet 3.5, R1-70B)。
  - `IQ 7-8`: 功能实装、深度文档、单元测试 (Flash 2.0, R1-14B)。
  - `IQ 4-6`: 文本格式化、物理资产普查、简单脚本 (Ollama-8B, Kimi)。

---

## 2. 算力池注入协议 (Asset Injection Protocol)

造物主后续提供的全量资料（API Keys, 代理地址, 物理工具路径）将通过以下流程“注入”利维坦：

1. **元数据声明**: 在 `D-Economy/data/assets/` 下建立描述文件。
2. **突触映射**: 生成对应的 `.yaml` 配置文件存入 `Z-Spore/archetypes/synapses/`。
3. **水位校准**: `ResourceTelemetry` 解析新工具的状态输出，将节点标记为 `ONLINE`。
4. **意图收编**: `CognitiveGateway` 自动识别新节点的 IQ 与成本，将其纳入套利算法。

---

## 3. 动态套利算法 (Arbitrage Engine)

```python
MatchScore = (IQ_Match * 0.5) + (Free_Priority * 0.3) + (Availability * 0.2)
```
- **IQ_Match**: `min(Node_IQ / Task_Required_IQ, 1.0)` -> 绝不浪费过剩智力。
- **Free_Priority**: 优先消耗已订阅或免费资源。
- **Availability**: 实时额度充足且延迟最低。

---
*“利维坦不生产算力，它只是一切算力的总线。”*
