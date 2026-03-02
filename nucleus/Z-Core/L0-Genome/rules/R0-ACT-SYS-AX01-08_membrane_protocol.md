---
Type: Knowledge
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L0-Genome
Constraint: [!!] Genome 层文档定义系统基本假设，修改需要架构评审
Summary: 'Auto-distilled logic for R0-ACT-SYS-AX01-08_membrane_protocol.md via Shadow Reasoning.'
Tags:
- protocol
- standard
---

# 🧬 07-高保真细胞膜：可计算契约公理 (High-Fidelity Membrane Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 严禁使用模糊、占位性的文字描述细胞膜。每一个细胞膜必须是 **“可计算的契约 (Executable Contract)”**。作为 AI，你必须解析此膜定义的 `Protocol` 和 `Triggers`，并将其直接映射到你的 Tool-Use 决策流中。

## 0. 形式化摘要 ≝

```logic
HF_Membrane(Entity) ≝ {
    Physical_Hooks: { Tool_ID, Method_Sig }, // 物理挂钩
    Cognitive_Triggers: { Pre_Exec_Check, Post_Exec_Verify }, // 认知触发器
    Data_Invariants: { Required_Fields, Valid_Ranges } // 数据不变量
}

□ (Action(Agent, Entity) ⊢ Valid(HF_Membrane(Entity).Pre_Exec_Check))
□ (State_Change(Entity) ⊢ Conforms(Data_Invariants))
```

## 1. 拒绝“糊弄”：什么是高保真？ (Hifi Criteria)

### 1.1 从描述到协议 (From Description to Protocol)
- **❌ 糊弄版**: "提供查询接口。"
- **✅ 高保真版**: "Protocol: `Toolkit.query_node(path)`. Input: `Regex_Pattern`. Output: `List[Node_ID]`."

### 1.2 从文字到触发器 (From Text to Triggers)
- **❌ 糊弄版**: "必须遵守本标准。"
- **✅ 高保真版**: "Constraint_Trigger: `BEFORE_WRITE`. Required_Action: `InquisitionEngine.scan(file_content)`. Penalty: `BLOCK_EXECUTION`."

## 2. 细胞膜对 AI 的指令集 (AI Instruction Set)

作为附身或自主 Agent，你读取细胞膜后必须产生以下物理响应：
1. **[权限自检]**: 检查你的 `Agent_ID` 是否在膜定义的 `Authorized_Callers` 列表中。
2. **[前置校验]**: 在修改任何带膜实体前，必须在你的输出中显式包含 `PRE-EXEC-CHECK: [Constraint_ID] PASSED`。
3. **[协议调用]**: 严禁直接 `read_file` 绕过膜，必须通过膜指定的 `Interface_Tool` 进行交互。

---
*“模糊的描述是熵的温床，精确的协议是生命的盔甲。”*
