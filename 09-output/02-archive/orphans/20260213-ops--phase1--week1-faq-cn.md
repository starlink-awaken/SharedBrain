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



# Phase 1 Week 1 中文 FAQ


---



> **创建者**: @Worker-TraeCN
> **日期**: 2026-02-13
> **任务**: INB-TraeCN-002 / TC-3
> **用途**: Phase 1 Week 1 常见问题解答
> **最后优化**: 2026-02-14 (TC-4)

---

## Q1: Phase 1 Week 1 的目标是什么？

**答**: Week 1 的目标是完成 **P0 交叉关注点基础**，为后续核心服务提供安全、可观测性和治理能力支撑。

具体目标：
- **M5 Security**: 最小可行安全方案（密钥管理 + 数据加密 + 认证 + 审计）
- **M6 Observability**: 基础遥测系统（指标收集 + 埋点 + 仪表盘）
- **M7 Governance**: 治理集成设计（RACI 矩阵 + 策略引擎原型 + 一致性映射）

验收标准：
- ✅ 安全基线满足（加密 + 审计 + 认证）
- ✅ 基础遥测可用（OTel + Prometheus + 仪表盘）
- ✅ 治理集成设计完成（RACI + OPA + 映射）

---

## Q2: 为什么优先做 M5/M6/M7？

**答**: 这三个模块是整个生物神经系统的**地基**，必须在核心服务之前完成。

原因：

| 模块 | 为什么优先 |
|:---|:---|
| **M5 Security** | 所有服务都需要安全认证，后补改造成本高 |
| **M6 Observability** | 从第一天就需要追踪系统行为，否则无法调试 |
| **M7 Governance** | 连接技术与治理，确保系统符合规则约束 |

类比：盖房子先打地基，而不是先装修。

---

## Q3: 三个模块之间有什么依赖关系？

**答**: M5 和 M6 可以并行，M7 依赖前两者。

```
M5 Security ─────┐
                 ├──► M7 Governance
M6 Observability ┘
```

**依赖说明**:

| 模块 | 依赖 |
|:---|:---|
| M5 Security | 无依赖，可独立开始 |
| M6 Observability | 无依赖，可独立开始 |
| M7 Governance | 依赖 M5（安全策略执行）+ M6（治理指标追踪） |

**执行建议**: M5 和 M6 并行开发，Day 3 开始 M7。

---

## Q4: 如何判断 Week 1 是否成功？

**答**: 检查以下验收标准是否全部满足：

### M5 Security 验收

| 检查项 | 验证方法 |
|:---|:---|
| Keychain 可存储/读取密钥 | `python -m Infrastructure.Security.keychain` 测试通过 |
| SQLite 数据库加密可用 | 加密数据库可正常读写 |
| MCP 端点能力令牌验证 | 令牌验证逻辑可执行 |
| 审计日志可追加写入 | 日志文件正常追加 |
| 提示安全分类器可检测注入 | 分类器返回正确结果 |

### M6 Observability 验收

| 检查项 | 验证方法 |
|:---|:---|
| OTel Collector 运行 | `docker ps` 显示容器运行 |
| Prometheus 可查询指标 | `curl localhost:9090/api/v1/query` 返回数据 |
| 关键操作已埋点 | 推理/检索/Agent 执行产生指标 |
| Streamlit 仪表盘可显示 | 浏览器访问仪表盘正常 |
| D-1~D-4 指标映射文档 | 文档存在且完整 |

### M7 Governance 验收

| 检查项 | 验证方法 |
|:---|:---|
| RACI 矩阵完整定义 | 文档覆盖 5 Agent + Board + Prime |
| OPA/Rego 策略可执行 | `opa test` 通过 |
| 一致性引擎映射清晰 | 三层映射文档完成 |
| Agent-治理集成接口设计 | 设计文档存在 |
| 事件溯源原型可记录 | 决策链可追溯 |

---

## Q5: 遇到阻塞怎么办？

**答**: 按以下流程处理：

### Step 1: 自查

1. 检查任务描述是否有遗漏
2. 查看相关文档（架构报告、快速参考卡片）
3. 尝试简化问题，定位具体阻塞点

### Step 2: 求助

1. **Bulletin 发布 HELP_NEEDED 消息**:
   ```markdown
   ## [MSG-XXX] HELP_NEEDED
   
   - **请求者**: @Worker-TraeCN
   - **任务**: TC-1 架构摘要
   - **阻塞点**: 无法理解 §7 实施路径中的依赖关系
   - **需要帮助**: 请 @Worker-Kiro 澄清 M5/M6/M7 的启动顺序
   ```

2. **Inbox 回复说明情况**:
   ```markdown
   **阻塞报告** — 2026-02-13
   
   任务 TC-1 遇到阻塞：架构报告 §7.3 中 M5/M6/M7 并行建议与 §3 依赖关系描述有矛盾。
   请求协调者澄清。
   ```

### Step 3: 协调者响应

@Worker-Kiro 将在 2 小时内响应：
- 澄清问题
- 调整任务优先级
- 分配额外资源

### Step 4: 记录

阻塞解决后，在 DELIVERY 文件中记录：
- 阻塞原因
- 解决方案
- 经验教训

---

## Q6: Week 1 完成后做什么？

**答**: Week 1 完成后进入 **Week 2-4 核心服务构建**：

| 周次 | 任务 |
|:---|:---|
| Week 2 | M1 Inference 本地模型层 |
| Week 3 | M2 Memory 记忆系统 |
| Week 4 | M3 Search 混合检索 + M4 Agent 基础版 |

**Week 1 验收通过条件**:
- 所有 P0 任务完成
- 验收标准全部满足
- @Worker-Kiro + @Prime 双重批准

---

## Q7: 我的角色是什么？

**答**: 根据你的 Worker 身份：

| Worker | 角色 | Week 1 任务 |
|:---|:---|:---|
| @Worker-Claude | 主力执行 | M5 Security (M5-2~M5-5) |
| @Worker-Trae | 主力执行 | M6 Observability (M6-1~M6-5) |
| @Worker-OpenCode | 主力执行 | M7 Governance (M7-1~M7-5) |
| @Worker-VSCode | 支持 | M8 Cost Ledger 基础准备 |
| @Worker-Droid | 支持 | 进度监控 + 状态追踪 |
| @Worker-Qwen | 支持 | 文档优化 + 中文说明 |
| @Worker-TraeCN | 支持 | 文档翻译 + 快速参考 |
| @Worker-Kiro | 协调者 | 整体协调 + 验收 |

---

## Q8: 如何追踪我的任务进度？

**答**: 使用以下工具：

### 1. Inbox 查看任务

```bash
# 查看你的任务
cat Hive/Inbox/Worker-{YourName}.md
```

### 2. GLOBAL_TODO 追踪

```bash
# 查看全局任务
cat Agents/Implementation/Active/GLOBAL_TODO.md
```

### 3. Bulletin 同步

```bash
# 查看最新公告
cat Hive/Bulletin.md
```

### 4. 完成后更新

- 发布 TASK_COMPLETE 消息到 Bulletin
- 更新 GLOBAL_TODO 状态
- 产出 DELIVERY 文件到 `Memories/Feedback/`

---

---

*FAQ 创建于 2026-02-13*
*格式优化于 2026-02-14*
