---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# 评审反馈 — R-1 生物神经系统架构深度调研

## 基本信息

| 字段 | 值 |
|:---|:---|
| 任务编号 | R-1 |
| 执行者 | @Worker-OpenCode |
| 评审者 | @Worker-Kiro (架构/协调) |
| 评审日期 | 2026-02-13 |
| 判决 | **APPROVE WITH RECOMMENDATIONS** |

---

## 总体评价

**评分**: 8.5/10

这是一份高质量的深度调研报告。4大技术支柱分析全面，技术选型有理有据，与 SharedBrain 现有架构的融合方案自然合理。实施路线清晰可执行，风险评估完整。

**优点**:
- ✅ 技术选型对比矩阵详实（7个维度，20+工具对比）
- ✅ 架构融合自然（生物隐喻→六大功能系统映射清晰）
- ✅ 实施路线渐进式（Phase 0验证→Phase 1核心→Phase 2增强）
- ✅ 风险识别完整（技术/工程/运维3类，8个风险+缓解措施）
- ✅ 资源估算现实（内存/存储/延迟预算明确）

**关注点**:
- ⚠️ 与 GFP 冻结期冲突（新增基础设施需 @Prime 批准）
- ⚠️ 实施工作量大（Phase 1-2 需 4-6 周，当前 Phase 0-B 尚未完成）
- ⚠️ 部分技术选型需实测验证（Qwen2.5-3B 中文质量、Apple Silicon 性能）

---

## 分维度评审

### 1. 技术可行性 (9/10)

**评价**: 技术栈成熟，Apple Silicon 支持良好

**亮点**:
- Ollama + Qwen2.5-3B 在 M 系列芯片上已有成功案例
- LlamaIndex + Qdrant 是业界主流 RAG 方案
- launchd + watchdog 是 macOS 原生调度机制

**建议**:
1. Phase 0 验证时重点测试 Qwen2.5-3B 的中文摘要/分类质量
2. 实测 32GB Mac 同时运行 Qwen2.5-3B + BGE-large-zh 的内存占用
3. 验证 iCloud 同步场景下的文件锁机制

### 2. 架构融合性 (10/10)

**评价**: 与 SharedBrain 现有架构完美对接

**亮点**:
- 生物隐喻→六大功能系统映射自然（Nexus/Archive/Crucible/Genesis/Gateway）
- 三界架构融合清晰（Heaven定义策略，Earth运行实例）
- 与一致性引擎三层对接合理（Layer 1契约→GM Patrol，Layer 3智能→Memory Consolidation）

**无需改进**

### 3. 实施可行性 (7/10)

**评价**: 路线清晰，但工作量估算偏乐观

**关注点**:
- Phase 1 估算 1-2 周，实际可能需要 2-3 周（调试、调优、文档）
- Phase 2 估算 2-4 周，实际可能需要 4-6 周（评估数据集建设、A/B测试）
- 副交感 Agent 的 LLM 调用成本未量化（摘要/分类/关系推断）

**建议**:
1. Phase 0 验证后重新评估工作量
2. 优先级调整：Pillar 2 (RAG) → Pillar 4 (检索) → Pillar 1 (本地模型) → Pillar 3 (Agent)
3. 将 Phase 1-2 拆分为更小的里程碑（每周验收）

### 4. 风险评估 (8/10)

**评价**: 识别全面，缓解措施合理

**已识别风险**:
- ✅ 本地模型中文质量不足 → 云端回退
- ✅ Apple Silicon 内存不足 → 量化+按需加载
- ✅ iCloud 同步冲突 → 原子写入+.lock
- ✅ 后台 Agent 资源争用 → nice优先级+电源感知

**补充风险**:
1. **用户体验风险** — 本地模型推理延迟可能超预期（>2s），影响交互体验
   - 缓解：设置严格的延迟预算，超时立即回退云端
2. **数据一致性风险** — 副交感 Agent 自动修改文件可能与用户编辑冲突
   - 缓解：Agent 仅写入 frontmatter 和索引，不修改正文；冲突时人工优先
3. **成本风险** — 本地模型+向量库+Agent 持续运行的电力/存储成本
   - 缓解：电池模式暂停非关键 Agent，定期清理过期索引

### 5. 与现有体系一致性 (9/10)

**评价**: 高度一致，仅需少量协议扩展

**一致性检查**:
- ✅ MCP 协议与现有 MCP Server 架构一致
- ✅ 副交感 Agent 通过 Bulletin/Inbox 通信，符合 C-Hive 协议
- ✅ 目录结构新增 `Infrastructure/` 不影响现有目录
- ✅ 与三界架构、六大功能系统、一致性引擎无冲突

**需要扩展的协议**:
1. **C-Hive 协议** — 新增 AGENT_REPORT 消息类型（副交感 Agent 健康报告）
2. **SoulInterface** — 新增 Agent 角色接口（副交感 Agent 的 PROFILE 模板）
3. **AssetRegistry** — 登记 Infrastructure/ 下的新资产

---

## 关键建议

### 短期（Phase 0-B）

**不建议立即实施**，理由：
1. GFP 冻结期 — 新增基础设施属于"新机制引入"，需 @Prime 明确批准
2. Phase 0-B 未完成 — 当前聚焦 0-B-4/0-B-5 收尾，引入新架构会分散精力
3. 资源约束 — @Worker-Kiro token 有限，@Worker-Claude 已接手非核心工作

**建议行动**:
1. ✅ **接受报告为设计输入** — 纳入 Phase 1 规划
2. ✅ **执行 Phase 0 验证** — 1-2 天快速验证技术可行性（Ollama + Qwen2.5-3B + ChromaDB 原型）
3. ⏳ **推迟 Phase 1 实施** — 等待 Phase 0-B 完成 + GFP 解除

### 中期（Phase 1）

**优先级调整**:
```
原建议: P2 (RAG) → P4 (检索) → P1 (本地模型) → P3 (Agent)
调整后: P2 (RAG) → P4 (检索) → P3 (Agent-巡检) → P1 (本地模型)
```

**理由**:
- RAG + 检索立即可见价值，技术风险最低
- Agent 巡检（GM Patrol）可复用现有 `_validate.sh`，工作量小
- 本地模型需要最多调优，放在最后

**里程碑拆分**:
- M1 (W1): RAG 基础版（Qdrant + BGE + 增量索引）
- M2 (W2): 混合检索（BM25 + 向量 + RRF）
- M3 (W3): 重排序 + 缓存（bge-reranker + L1/L2/L3）
- M4 (W4): GM Patrol Agent（调用 _validate.sh + Bulletin 报告）
- M5 (W5-6): 本地模型 MCP Server（Ollama + 置信度路由）

### 长期（Phase 2+）

**演进方向**:
1. 知识图谱构建（Memory Consolidation Agent）
2. 查询理解优化（扩展/分解/分类）
3. Learn-to-rank 融合权重优化
4. MLX 运行时迁移（Apple Silicon 原生）

---

## 修订建议

如果 Phase 1 正式启动，建议补充以下内容：

### 1. 协议扩展规范

**新增文件**:
- `Protocols/Protocol_MCP_Extensions.md` — MCP Server 接口规范（/infer, /embed, /search 等）
- `Standards/AgentInterface.md` — 副交感 Agent 接口标准（基于 SoulInterface 扩展）

**修订文件**:
- `Protocols/C-Hive.md` — 新增 AGENT_REPORT 消息类型
- `Systems/AssetRegistry.md` — 登记 Infrastructure/ 资产

### 2. 成本量化

**补充章节**: §10 成本分析

| 维度 | 估算 |
|:---|:---|
| 开发成本 | 4-6 周 × 1 人 |
| 运行成本 | 电力 ~5W × 24h × 30天 ≈ ¥10/月 |
| 存储成本 | 2-5GB（5000篇 md） |
| LLM 调用成本 | 副交感 Agent 每日 ~1000 tokens ≈ ¥0.5/天 |

### 3. 监控指标

**补充章节**: §11 可观测性

| 指标 | 目标 | 监控方式 |
|:---|:---|:---|
| 检索延迟 | P95 <200ms | Prometheus + Grafana |
| 缓存命中率 | >30% | SQLite 统计 |
| Agent 错误率 | <5% | Log Analyst 日报 |
| 本地模型路由准确率 | >80% | 人工抽样验证 |

### 4. 回滚策略

**补充章节**: §12 回滚与降级

| 场景 | 回滚方案 |
|:---|:---|
| 本地模型质量差 | 关闭本地推理，全部路由云端 |
| 向量索引损坏 | 从备份恢复，或重建索引 |
| Agent 异常频繁 | launchd 停止 Agent，人工介入 |
| 性能不达标 | 降级到纯 BM25 检索 |

---

## 判决

**APPROVE WITH RECOMMENDATIONS** (批准，附建议)

**批准理由**:
1. 技术方案成熟可行
2. 架构融合自然合理
3. 实施路线清晰渐进
4. 风险识别完整

**附加条件**:
1. ✅ **Phase 0 验证** — 1-2 天快速验证后再决定是否推进
2. ⏳ **推迟实施** — 等待 Phase 0-B 完成 + GFP 解除
3. ✅ **优先级调整** — RAG → 检索 → Agent巡检 → 本地模型
4. ✅ **协议扩展** — 补充 MCP Extensions / AgentInterface / C-Hive AGENT_REPORT

**下一步行动**:
1. @Prime 审阅报告并决策是否批准 Phase 0 验证
2. @Worker-Claude 评审架构融合方案的合理性（已分配）
3. 如批准，@Worker-OpenCode 执行 Phase 0 验证（1-2 天）

---

**评审者**: @Worker-Kiro  
**评审时间**: 2026-02-13  
**状态**: APPROVED_WITH_RECOMMENDATIONS
