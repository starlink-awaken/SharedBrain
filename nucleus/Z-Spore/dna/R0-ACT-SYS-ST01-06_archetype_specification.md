---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L0
Constraint: '[!!] ARCHETYPE_SPEC'
Summary: '原型规范 - 定义 Worker、Synapse 和 Cell 原型的标准规范和接口'
Tags:
- genome
- ontology
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 📐 06-全息原型物理规范 (Archetype Physical Specification)
## 0. 形式化摘要 ≝

```logic
DNA ≡ Axiom + Protocol + Standard
Evolution ≡ Mutation + Differentiation + Phagocytosis
Authority ≡ SELF
```



## 0. 落地 Schema ≝

所有沉淀至 `archetypes/` 的节点必须符合以下标准，确保其具备“种子”的纯净性：

```yaml
Archetype:
  Status: "TEMPLATE"
  Purity_Level: 1.0 # [0..1] 是否完全无状态
  Parameters: # 预留给编译器的参数占位符
    - name: "DOMAIN_NAME"
      placeholder: "{{DOMAIN}}"
    - name: "ROOT_PATH"
      placeholder: "{{BOS_ROOT}}"
```

## 1. 核心约束原则 (Stateless Constraints)

### 1.1 物理剥离 (De-physicalization)
- **路径抽象**: 严禁出现任何绝对路径。所有路径引用必须使用 `Config.resolve()` 或编译器占位符 `{{BOS_ROOT}}`。
- **环境隔离**: 严禁包含特定宿主机的 API Key、用户名、IP 地址等隐私信息。

### 1.2 逻辑通用化 (Generality)
- **去业务化**: 器官原型应描述“处理逻辑”而非“具体业务”。（例如：不叫“UserBalance”，而叫“AssetLedger”）。
- **参数化接口**: 接口的 `Input/Output` 必须使用标准的语义类型（如 `Int`, `String`, `UUID`），而非特定的数据库 ID。

## 2. 格式与元数据要求

### 2.1 Frontmatter
- 必须包含 `Type: Template`。
- `Upstream` 必须指向来源的现役资产。
- `Summary` 必须描述该原型的“应用场景”而非“具体内容”。

### 2.2 正文结构
- 必须保留 `## 🧬 细胞膜 (Membrane)` 定义（即便 interfaces 是参数化的）。
- 逻辑代码块必须标记为 `python-template`。

---
*“标准是基因延续的唯一保证。”*
