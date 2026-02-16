---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# 🛠️ 10-support — 工具与支持 (L4 Support Tools)


---

## 1. 形式化定义 (Formal Definition)

10-support 是 SharedBrain 的**能力供给层 (Capabilities Layer)**，提供执行任务所需的过程资产和自动化工具。

```
L4_Support ≝ {
    Assets: {Script, Template, Tool, Capability},
    State: {Versioned, Executable},
    Operations: {Execute, Instantiate, Import}
}

Constraint: ∀a ∈ Assets, maintainable(a) ∧ documented(a)
```

## 2. 核心组件 (Core Components)

### 2.1 📜 Scripts (`01-scripts/`)
*   **定义**: 可执行的自动化脚本。
*   **关联协议**: `L2 Automation Policy`
*   **用途**: 提供系统的**动态能力 (Dynamics)**。
*   **示例**: `synapse.py` (神经突触连接), `governance_check.py` (合规检查)。

### 2.2 📐 Templates (`03-templates/`)
*   **定义**: 标准化的文档与结构模板。
*   **关联协议**: `L2 Document Standard`
*   **用途**: 确保系统的**一致性 (Consistency)**。
*   **示例**: `rfc-template.md`, `ten-pillar-template.md`。

### 2.3 🧩 Capabilities (`04-capabilities/`)
*   **定义**: Worker 的技能定义与模式库。
*   **关联协议**: `Soul Interface`
*   **用途**: 定义系统的**意志表达 (Will)**。
*   **示例**: `Patterns/` (设计模式)。

## 3. 层级映射 (Layer Mapping)

| L2 协议 (规则) | L4 支持 (Asset) | 用途 |
|:---|:---|:---|
| Governance Check | `01-scripts/governance_check.py` | 自动化合规验证 |
| Document Std | `03-templates/rfc-template.md` | 标准化 RFC 创建 |
| Soul Interface | `04-capabilities/Patterns/` | 技能复用 |

## 4. 关键文件索引 (Key Files)

- **Script Index**: `10-support/01-scripts/README.md` (需创建)
- **Template Index**: `10-support/03-templates/README.md` (需创建)
- **Master Script**: `10-support/01-scripts/synapse.py` (核心神经中枢)

## 5. 维护与治理 (Governance)

*   **@Builder**: 负责工具的开发与维护。
*   **@Worker-Kiro**: 负责模板的更新与分发。
*   **@GM**: 负责核心脚本 (`synapse.py`) 的安全审计。

---

*Verified by: @Worker-Antigravity*
