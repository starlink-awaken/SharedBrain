# 📜 RFC Discussion: VISION & MAP Strategic Documents
**Status**: RFC (Request for Comments)
**Date**: 2026-02-11
**Origin**: Committee Discussion (Architect, Algorithm, Engineer, Designer)
**Author**: @Keeper (Project Committee Secretary)

---

## 1. 讨论背景

用户提交了两个战略文件进行委员会讨论：
1. **VISION_DigitalSpecies.md**: "数字物种"愿景，定义 Prime/Echoes 架构
2. **MAP.md**: 4层认知架构 (VISION → CONSTITUTION → CONTEXT → PROTOCOLS)

---

## 2. 委员会审议结果汇总

### 2.1 VISION_DigitalSpecies.md

| 委员 | 审议结果 | 核心意见 |
|:---|:---:|:---|
| Architect | ⚠️ 修改后批准 | 需补充权限传递、Echo Registry、Kill Switch 技术方案 |
| Algorithm | ⚠️ 需修改 | 缺少裁决算法、Sync 数学模型、Kill Switch 安全协议 |
| Engineer | ✅ 工程可行 | Echo-Lite 1-2周，Echo-Standard 2-4周，Echo-Advanced 1-3月 |
| Designer | ⚠️ 需优化 | 缺少用户旅程图、界面原型、信任设计规范 |

### 2.2 MAP.md

| 委员 | 审议结果 | 核心意见 |
|:---|:---:|:---|
| Architect | ✅ 批准 | 4层架构与现有体系高度一致 |
| Algorithm | ✅ 批准 | 逻辑清晰，层级关系明确 |
| Engineer | ✅ 批准 | 与现有 Protocols/Constitution 兼容性良好 |
| Designer | ⚠️ 需简化 | 对用户心智负担重，需要"用户友好翻译层" |

---

## 3. 详细审议意见

### ────────────────────────────────────────────────────────────────

### VISION_DigitalSpecies.md 详细意见

#### 3.1 Prime Directive 裁决机制 (Algorithm)

**问题**: 第47-48行仅提出"建立最高指令"，但未定义**裁决机制**。

**建议**:
```markdown
## Prime Directive 裁决矩阵

| 决策类型 | Echo 类型 | 优先级 | 裁决规则 |
|:---|:---|:---:|:---|
| 财务决策 | Echo-Consigliere | P0 | Consigliere > Tutor > Mentor |
| 教育决策 | Echo-Tutor | P0 | Tutor > Consigliere > Mentor |
| 职业决策 | Echo-Mentor | P0 | Mentor > Consigliere > Tutor |
| 价值观冲突 | - | P-1 | Prime (User) 介入 |

## Emergency Override Protocol

触发条件:
- 用户明确说"停止"、"不准"
- Echo 检测到可能的危害内容
- 价值观偏离度 > 阈值 (建议: 0.3)

动作:
- Echo 进入暂停状态
- 通知 Prime 进行人工审核
- 审核通过后恢复
```

#### 3.2 Periodic Sync 数学模型 (Algorithm)

**建议**:
```markdown
## 值同步数学模型

定义:
- P_t = Prime 在时间 t 的价值观向量
- E_t = Echo 在时间 t 的价值观向量
- α = 价值观纠正系数 (建议: 0.7)
- β = 知识融合系数 (建议: 0.3)

收敛公式:
ΔV = α × (P_t - E_t)  # 价值观收敛
ΔK = β × merge(E_t.knowledge, P_t.knowledge)  # 知识融合

触发条件:
- 每 100 轮对话
- 价值观偏离度 > 0.2
- 用户触发手动同步
```

#### 3.3 Kill Switch 安全协议 (Algorithm + Architect)

**建议**:
```markdown
## Kill Switch 技术规范

### 架构
┌─────────────────────────────────────────┐
│  Kill Switch Controller (独立进程)        │
├─────────────────────────────────────────┤
│  - 与 Echo 运行环境完全隔离               │
│  - 物理隔离 + 逻辑隔离                   │
│  - 定期心跳检测                          │
└─────────────────────────────────────────┘

### 认证机制
1. **标准终止** (Echo 非活跃时)
   - User 确认即可

2. **紧急终止** (Echo 活跃时)
   - 语音确认: "终止 [Echo名称]"
   - 或密码确认: "我的终止密码"
   - 或双击确认: 30秒内两次确认

3. **强制终止** (系统异常时)
   - 管理员介入
   - 完整审计日志
```

#### 3.4 Echo 权限传递机制 (Architect)

**建议**:
```markdown
## Capability-Based Security 模型

### Token 结构
{
  "echo_id": "Echo-Tutor-001",
  "capabilities": ["READ_CONTEXT", "ANSWER_QUESTION"],
  "restrictions": ["NO_FINANCIAL_ADVICE", "NO_MEDICAL_ADVICE"],
  "expires": "2026-03-11",
  "prime_signature": "RSA-SHA256(..."
}

### 权限等级
| 等级 | 权限 | 适用 Echo |
|:---|:---|:---|
| L1 只读 | READ_CONTEXT | Echo-Lite |
| L2 受限 | READ + ANSWER + SUGGEST | Echo-Standard |
| L3 标准 | READ + ANSWER + SUGGEST + LIMITED_ACTION | Echo-Advanced |
| L4 自治 | FULL_ACCESS (含 Sync + Learn) | Echo-Prime |

### 权限验证流程
User Request → Echo → Capability Token → Prime Validator → 执行/拒绝
```

#### 3.5 用户体验设计 (Designer)

**Echo Dashboard MVP**:
```markdown
## Echo 管理界面 (MVP)

### 必需功能
┌─────────────────────────────────────────┐
│  🧠 Prime Dashboard                       │
├─────────────────────────────────────────┤
│  [创建 Echo]    [全局设置]    [日志]      │
├─────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐        │
│  │ 📚 Tutor    │ │ 👫 Consigli │        │
│  │ ✅ Active   │ │ 🔄 Syncing  │        │
│  │ 👤 孩子用   │ │ 👤 伴侣用   │        │
│  └─────────────┘ └─────────────┘        │
│  ┌─────────────┐                        │
│  │ 🎯 Mentor   │                        │
│  │ 🟡 Idle     │                        │
│  │ 👤 团队用   │                        │
│  └─────────────┘                        │
├─────────────────────────────────────────┤
│  🔄 上次同步: 2小时前 | 匹配度: 98%      │
│  ⚠️ 警报: 0 | 待确认: 1                 │
└─────────────────────────────────────────┘

### 终止流程
┌─────────────────────────────────────────┐
│  🛑 确认终止 Echo-Tutor？                 │
├─────────────────────────────────────────┤
│  ⚠️ 此操作将立即停止该 Echo 的所有活动    │
│  📁 对话历史将保留 30 天后可手动删除       │
├─────────────────────────────────────────┤
│  [取消]    [暂缓 24h]    [立即终止 🔴]   │
└─────────────────────────────────────────┘
```

**用户旅程图**:
```markdown
## Echo 用户旅程

Phase 1: 发现
└── User 发现需要数字分身
    └── 触发: "我需要帮我孩子辅导数学"

Phase 2: 创建
└── User 点击"创建 Echo"
    └── 选择类型: Tutor / Consigliere / Mentor
    └── 配置参数: 价值观输入 / 知识库选择
    └── 确认创建

Phase 3: 初始同步
└── Echo 加载 Prime Context
    └── 价值观对齐
    └── 知识迁移
    └── 首次激活

Phase 4: 日常使用
└── Echo 运行
    └── 用户交互
    └── 定期 Sync
    └── 状态监控

Phase 5: 管理/终止
└── User 发起终止
    └── Kill Switch 触发
    └── 数据清理
    └── 确认结束
```

### ────────────────────────────────────────────────────────────────

### MAP.md 详细意见

#### 3.6 用户友好翻译层 (Designer)

**问题**: 4层架构对开发者友好，但对普通用户心智负担重。

**建议**:
```markdown
## SharedBrain 用户心智模型（简化版）

┌─────────────────────────────────────────────────────┐
│  🧠 你 (Prime)                                       │
│     你是中心，你的价值观、记忆、技能是核心           │
├─────────────────────────────────────────────────────┤
│  👥 你的数字分身 (Echoes)                             │
│     根据不同场景创建的代理：                          │
│     - 📚 Tutor: 帮孩子学习                          │
│     - 👫 Consigliere: 帮你做重要决策                │
│     - 🎯 Mentor: 帮团队成长                          │
├─────────────────────────────────────────────────────┤
│  🔄 他们会定期和你校准，确保价值观一致                │
│  🛑 你随时可以终止任何一个分身                        │
│  ⚠️ 他们如果"行为异常"会通知你                       │
└─────────────────────────────────────────────────────┘

### 开发者视角 vs 用户视角

| 层级 | 开发者语言 | 用户语言 |
|:---|:---|:---|
| L1 VISION | Identity Definition | "我是谁" |
| L2 CONSTITUTION | Governance Rules | "我不能做什么" |
| L3 CONTEXT | Strategy & State | "我现在要做什么" |
| L4 PROTOCOLS | Automation Rules | "怎么自动做" |
```

---

## 4. 实施建议

### 4.1 短期行动 (1-2周)

| 行动 | 负责人 | 输出 |
|:---|:---|:---|
| 创建 VISION 正式文档 | @Keeper | `Context/VISION.md` |
| 设计 Echo Dashboard MVP | @Designer | 界面原型 |
| 实现 Echo-Lite 原型 | @Engineer | 可运行原型 |
| 定义 Capability Token 规范 | @Architect | 技术规范 |

### 4.2 中期计划 (1-3月)

| 阶段 | 目标 | 产出 |
|:---|:---|:---|
| Phase 1 | Echo-Lite MVP | 只读共享 + Revoke |
| Phase 2 | Echo-Standard | 受限代理 + Sync |
| Phase 3 | Echo-Advanced | 自主学习 + 智能 Sync |

### 4.3 依赖关系

```
VISION_DigitalSpecies.md (战略)
        ↓
MAP.md (架构)
        ↓
Echo Registry (基础设施)
        ↓
Echo-Lite Prototype (实现)
```

---

## 5. 行动项

| 行动项 | 负责人 | 优先级 |
|:---|:---|:---|
| 补充 Prime Directive 裁决矩阵 | @Algorithm | P0 |
| 定义 Sync 数学模型 | @Algorithm | P0 |
| 设计 Kill Switch 安全协议 | @Architect | P0 |
| 设计 Echo Capability Token | @Architect | P0 |
| 创建 Echo Dashboard 原型 | @Designer | P0 |
| 简化 MAP 用户层 | @Designer | P1 |
| 实现 Echo-Lite MVP | @Engineer | P1 |

---

## 6. 下一步

1. **修订 VISION_DigitalSpecies.md**: 补充 Architect/Algorithm 建议的技术规范
2. **简化 MAP.md**: 增加 Designer 建议的用户友好翻译层
3. **创建 Echo Registry 规范**: 定义 Echo 类型注册机制
4. **启动 Echo-Lite 原型**: 基于现有 Context 机制实现只读共享

---

*RFC Discussion Created by @Keeper*
*Status: Open for Comments*
