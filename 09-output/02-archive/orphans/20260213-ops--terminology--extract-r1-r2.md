---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Operations'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# SharedBrain 关键术语中英对照表


---



> **任务编号**: QW-2  
> **执行者**: @Worker-Qwen  
> **日期**: 2026-02-13  
> **来源**: R-1/R-2 报告提取  
> **状态**: ✅ 完成  

---

## 目录

- [A. 核心架构术语](#a-核心架构术语)
- [B. 生物隐喻术语](#b-生物隐喻术语)
- [C. 治理与协议术语](#c-治理与协议术语)
- [D. 技术组件术语](#d-技术组件术语)
- [E. 战略与度量术语](#e-战略与度量术语)

---

## A. 核心架构术语

| 中文术语 | English Term | 定义 |
|----------|--------------|------|
| SharedBrain | SharedBrain | 个人 AI 基础设施，人类用户意志的延伸 |
| 三界架构 | Three Realms Architecture | 神界(法则源头) / 世界(法则运行) / 凡间(法则体验) |
| 五层架构 | Five-layer Architecture | L0天道层 / L1愿景层 / L2宪法层 / L3战略层 / L4执行层 |
| 六大功能系统 | Six Functional Systems | Forge(构建) / Crucible(批判) / Nexus(综合) / Archive(守护) / Gateway(交互) / Genesis(演化) |
| 神庙系统 | Temple System | 规则执行与管理的基础设施 |
| 灵器 | Lingqi (Spirit Tools) | 与神庙系统交互的工具 |
| 一致性引擎 | Consistency Engine | 确保系统各部分一致性的机制 |
| 元建模 | Meta-modeling | 对模型本身的建模，M0-M3四层 |
| 目录契约 | Directory Contract | 文件组织的契约(_contract.md/_template.md等) |
| 外部边界模型 | External Boundary Model | 系统与外界交互的模型 |

---

## B. 生物隐喻术语

| 中文术语 | English Term | 定义 |
|----------|--------------|------|
| 生物神经系统 | Biological Nervous System | 用生物神经系统类比 AI 系统架构 |
| 脊髓反射 | Spinal Reflex | 本地小模型处理高频简单任务 |
| 小脑协调 | Cerebellar Coordination | 本地模型处理中等复杂度任务 |
| 丘脑中继 | Thalamic Relay | 置信度不足时路由到云端 |
| 海马体记忆 | Hippocampal Memory | RAG + 多级缓存的记忆索引 |
| 副交感自治 | Parasympathetic Autonomy | 自动运行的后台 Agent 网络 |
| 感觉皮层 | Sensory Cortex | 混合检索 + 重排序机制 |
| 反射弧 | Reflex Arc | 本地处理高频任务的机制 |
| 置信度分流 | Confidence Routing | 根据置信度决定本地或云端处理 |
| 神经系统解剖学 | Neural System Anatomy | 描述系统结构的层面 |
| 神经系统生理学 | Neural System Physiology | 描述系统运行时行为的层面 |

---

## C. 治理与协议术语

| 中文术语 | English Term | 定义 |
|----------|--------------|------|
| Soul Interface | Soul Interface | 角色接口标准，12维度定义 |
| C-Hive | C-Hive | Hive 通信协议，公告板+收件箱双频道 |
| RFC | Request for Comments | 改进提案和标准制定流程 |
| Worker | Worker | 临时角色，参与创世协议执行 |
| Board | Board | 董事会，B.D.S.K.四成员 |
| @GM | @GM | 规则执行者，L0天道层角色 |
| @Avatar | @Avatar | 数字分身，L1愿景层角色 |
| @Prime | @Prime | 人类用户，系统创造者和所有者 |
| 冷启动协议 | Cold Start Protocol | AI Agent 启动时的标准流程 |
| 热启动协议 | Hot Start Protocol | AI Agent 重新激活时的同步流程 |
| 优雅下线协议 | Graceful Shutdown Protocol | AI Agent 关闭时的收尾流程 |
| 任务生命周期 | Task Lifecycle | PICKUP → PROGRESS → DELIVERY 流程 |

---

## D. 技术组件术语

| 中文术语 | English Term | 定义 |
|----------|--------------|------|
| MCP | Model Context Protocol | 本地模型与应用间的通信协议 |
| RAG | Retrieval Augmented Generation | 检索增强生成技术 |
| Ollama | Ollama | 本地 LLM 运行时框架 |
| llama.cpp | llama.cpp | 高性能 LLM 推理引擎 |
| MLX | MLX | Apple 原生机器学习框架 |
| Qwen2.5-3B | Qwen2.5-3B | 3B参数中文能力最强的模型 |
| BGE-large-zh | BGE-large-zh | 中文向量化模型 |
| Qdrant | Qdrant | 向量数据库 |
| LlamaIndex | LlamaIndex | 文档索引框架 |
| SQLCipher | SQLCipher | SQLite 加密扩展 |
| Keychain | Keychain | macOS 密钥管理系统 |
| OpenTelemetry | OpenTelemetry | 可观测性框架 |
| Prometheus | Prometheus | 指标收集系统 |
| Macaroons | Macaroons | 分布式授权令牌 |
| PASETO | PASETO | 现代安全令牌标准 |
| OPA | Open Policy Agent | 策略引擎 |
| Rego | Rego | OPA 策略查询语言 |

---

## E. 战略与度量术语

| 中文术语 | English Term | 定义 |
|----------|--------------|------|
| 战略缺口 | Strategic Gap | 技术实现与战略目标间的差距 |
| P0/P1/P2 | Priority 0/1/2 | 任务优先级分类 |
| 蓝图目标 | Blueprint Goals | G-0到G-5的战略目标 |
| 度量维度 | Measurement Dimensions | D-1到D-4的度量标准 |
| 治理健康 | Governance Health | RFC合规率、策略违规次数等 |
| 决策质量 | Decision Quality | 检索准确率、一致性分数等 |
| 知识指标 | Knowledge Metrics | 索引大小、检索成功率等 |
| Agent进化 | Agent Evolution | 任务成功率、协作效率等 |
| 置信度阈值 | Confidence Threshold | 决定本地/云端处理的阈值 |
| 混合检索 | Hybrid Retrieval | 多种检索策略组合使用 |
| 重排序 | Re-ranking | 对检索结果重新排序优化 |
| 三层缓存 | Three-tier Cache | L1热/L2温/L3冷缓存架构 |

---

## 附录：缩写对照表

| 缩写 | 全称 | 中文含义 |
|------|------|----------|
| LLM | Large Language Model | 大语言模型 |
| API | Application Programming Interface | 应用程序接口 |
| SDK | Software Development Kit | 软件开发工具包 |
| MVP | Minimum Viable Product | 最小可行产品 |
| POC | Proof of Concept | 概念验证 |
| CI/CD | Continuous Integration/Continuous Deployment | 持续集成/持续部署 |
| SLA | Service Level Agreement | 服务水平协议 |
| KPI | Key Performance Indicator | 关键绩效指标 |
| UX | User Experience | 用户体验 |
| AI | Artificial Intelligence | 人工智能 |
| R&D | Research and Development | 研发 |
| QA | Quality Assurance | 质量保证 |

---

**术语表更新时间**: 2026-02-13  
**来源文档**: R-1/R-2 报告  
**提取策略**: 从技术实现和战略目标两个维度提取核心术语
