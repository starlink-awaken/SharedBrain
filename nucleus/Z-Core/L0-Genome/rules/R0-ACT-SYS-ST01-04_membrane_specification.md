---
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R0-ACT-SYS-ST01-04_membrane_specification.md via Shadow Reasoning.'
Tags:
- gene
- differentiated
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md

---

# 📐 04-物理细胞膜执行标准 (Physical Membrane Specification)
## 0. 形式化摘要 ≝

```logic
Protocol ≡ Constraints + Implementation + Verification
Standard ≡ Interface + Contract + Validation
Authority ≡ nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
```



## 0. 落地 Schema ≝

所有实体必须在 Frontmatter 或 代码头部包含以下 Schema 定义：

```yaml
Membrane:
  Inheritance: "Base_Protocol_v1" # 继承的底层协议
  Authority: 
    Primary: "Path/To/Creator"
    Secondary: ["Path/To/Related", "Path/To/Constraint"]
  Interfaces:
    - name: "method_name"
      desc: "Method description"
      schema: { input: {}, output: {} }
  Constraints:
    - type: "Naming"
      rule: "R[0-9]-.*"
    - type: "Dependency"
      rule: "No_Direct_IO"
```

## 1. 对外接口落地标准 (External Implementation)

### 1.1 协议节点 (Markdown)
必须包含 `## 🛠️ 对外接口` 标题，下列出的每一项必须对应系统的一个 `Ability` 或 `Standard`。

### 1.2 器官节点 (Python)
- 必须通过 `@interface` 装饰器或特定的 `__interfaces__` 变量暴露方法。
- **严禁**外界直接调用未暴露的私有方法（以 `_` 开头）。

## 2. 对内约束落地标准 (Internal Implementation)

### 2.1 规则节点 (Markdown)
必须包含 `## ⛓️ 对内约束` 标题，定义的规则必须是**可计算的 (Computable)**。例如：“所有下层文件必须带有 Created 标签”。

### 2.2 器官节点 (Python)
- 必须实现 `validate_internal_state()` 方法。
- 所有的 `write` 操作必须包裹在 `with self.constraint_check():` 上下文中。

## 3. 通用底层协议 (Base Support)
系统提供 `Z-Microkernel/base_membrane.py` 作为所有 Python 器官的基类，强制实现 `ping`, `health`, `metadata` 接口。

---
*“标准是分化的前提。”*