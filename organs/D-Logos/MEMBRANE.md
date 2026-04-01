---
Type: Membrane
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: D-Logos
Constraint: '[!!] DOCUMENT_GENOME_INTEGRITY'
Membrane:
  Protocol: Logos_Contract_v1
  Interfaces:
  - name: scan_alignment
    hook: D-Logos/organs/alignment_engine.py::AlignmentEngine.scan
    desc: 扫描文档和代码，验证对齐状态。
  - name: get_index
    hook: D-Logos/organs/agent_index_provider.py::AgentIndexProvider.get_*
    desc: 获取 Agent 智能索引（只读）。
  - name: update_doc
    hook: D-Logos/organs/doc_genome_manager.py::DocGenomeManager.update_doc
    desc: 更新文档（需对齐检查）。
  Constraints:
  - trigger: BEFORE_DOC_UPDATE
    action: REQUIRE_ALIGNMENT_CHECK
    desc: 文档更新前必须通过对齐检查。
  - trigger: AFTER_DOC_UPDATE
    action: REFRESH_INDEX_CACHE
    desc: 文档更新后必须刷新 Agent 索引缓存。
  - trigger: LOW_ALIGNMENT_RATE
    action: BLOCK_DOC_DELETION
    threshold: 70.0
    desc: 对齐率低于 70% 时禁止删除文档。
Class: OrganMembrane
Created: '2026-03-05'
Updated: '2026-03-05'
Upstream: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-08_membrane_protocol.md
Summary: '逻各斯域细胞膜 - 定义文档基因组完整性约束、对齐验证触发器和索引刷新机制'
Tags:
- documentation
- genome
- membrane
Authority: organs/D-Logos/AGENTS.md
---

# 🧬 D-Logos 细胞膜：文档基因组完整性契约 (Document Genome Integrity Contract)

## 🤖 AI Semantic Context
> **AI 指引**: 严禁绕过此细胞膜直接修改文档。每一个文档操作必须先执行 **前置对齐检查（Pre-Alignment Check）**，操作后必须执行 **索引缓存刷新（Index Cache Refresh）**。作为 AI，你必须解析此膜定义的 `Protocol` 和 `Constraints`，并将其直接映射到你的 Tool-Use 决策流中。

## 0. 形式化摘要 ≝

```logic
Logos_Membrane(Ω) ≝ {
    Protocol: Logos_Contract_v1,
    Interfaces: {
        scan_alignment: AlignmentEngine.scan,
        get_index: AgentIndexProvider.get_*,
        update_doc: DocGenomeManager.update_doc
    },
    Constraints: {
        BEFORE_DOC_UPDATE: REQUIRE_ALIGNMENT_CHECK,
        AFTER_DOC_UPDATE: REFRESH_INDEX_CACHE,
        LOW_ALIGNMENT_RATE: BLOCK_DOC_DELETION (threshold: 70.0)
    }
}

□ (Action(Agent, update_doc) ⊢ Valid(alignment_rate ≥ 70.0))
□ (State_Change(doc) ⊢ Conforms(index_cache_fresh))
□ (alignment_rate < 70.0 ⊢ Block(delete_doc))
```

---

## 1. 协议规范 (Protocol Specification)

### 1.1 scan_alignment - 对齐扫描接口

**Protocol**: `AlignmentEngine.scan(docs_dir: Path, code_dir: Path) → ScanResult`

**Input**:
- `docs_dir`: 文档目录路径（默认：`docs/`）
- `code_dir`: 代码目录路径（默认：`.`）

**Output**:
- `ScanResult`: 包含 `doc_ast_path` 和 `impl_manifest_path`

**Usage**:
```python
from organs.D_Logos.alignment_engine import AlignmentEngine

engine = AlignmentEngine()
result = engine.scan(docs_dir=Path("docs"), code_dir=Path("."))
print(f"Doc AST: {result.doc_ast_path}")
print(f"Implement Manifest: {result.impl_manifest_path}")
```

---

### 1.2 get_index - 索引查询接口

**Protocol**: `AgentIndexProvider.get_*(name: str = None) → IndexResult`

**Supported Methods**:
- `get_code_structure()` → 代码结构索引
- `get_api_reference(name)` → API 参考索引
- `get_config_ref()` → 配置参考索引
- `get_error_codes()` → 错误码索引
- `get_quick_start()` → 快速开始索引
- `get_task_recipes()` → 任务食谱索引
- `get_change_log()` → 变更日志索引
- `get_meta_doc()` → 元文档索引

**Input**:
- `name`: 可选，实体名称（用于 API 参考）

**Output**:
- `IndexResult`: 对应类型的索引数据

**Usage**:
```python
from organs.D_Logos.agent_index_provider import AgentIndexProvider

index = AgentIndexProvider()

# 查询代码结构
structure = index.get_code_structure()
print(f"Modules: {len(structure.modules)}")
print(f"Classes: {len(structure.classes)}")

# 查询 API
api = index.get_api_reference("SymphonyStageManager")
print(api.signature)
```

---

### 1.3 update_doc - 文档更新接口

**Protocol**: `DocGenomeManager.update_doc(doc_id: str, content: str) → bool`

**Input**:
- `doc_id`: 文档唯一标识符
- `content`: 文档内容（Markdown 格式）

**Output**:
- `bool`: 更新是否成功

**Constraints**:
- ✅ 必须先通过 `BEFORE_DOC_UPDATE` 检查
- ✅ 必须对齐率 ≥ 70%
- ✅ 操作后自动触发 `AFTER_DOC_UPDATE`

**Usage**:
```python
from organs.D_Logos.doc_genome_manager import DocGenomeManager

manager = DocGenomeManager()

# 更新文档（自动执行约束检查）
success = manager.update_doc(
    doc_id="README.md",
    content="# Updated README\n\n..."
)

if success:
    print("文档更新成功，索引缓存已刷新")
else:
    print("文档更新失败，请检查对齐状态")
```

---

## 2. 约束触发器 (Constraint Triggers)

### 2.1 BEFORE_DOC_UPDATE - 文档更新前置检查

**Trigger**: `BEFORE_DOC_UPDATE`

**Action**: `REQUIRE_ALIGNMENT_CHECK`

**Description**: 文档更新前必须执行对齐检查，确保文档基因组完整性。

**Check Logic**:
```python
def _check_before_doc_update(self, doc_id: str) -> bool:
    # 1. 获取当前对齐率
    alignment_rate = self._get_current_alignment_rate()

    # 2. 检查是否低于阈值
    if alignment_rate < 70.0:
        # 3. 如果是删除操作，直接阻止
        if self._is_deletion(doc_id):
            raise ConstraintViolationError(
                f"对齐率 {alignment_rate:.1f}% < 70%，禁止删除文档"
            )

    # 4. 检查文档格式
    if not self._validate_doc_format(content):
        raise ConstraintViolationError("文档格式验证失败")

    # 5. 检查基因组完整性
    if not self._check_genome_integrity():
        raise ConstraintViolationError("文档基因组完整性检查失败")

    return True
```

**Penalty**:
- 违反此约束 → `BLOCK_EXECUTION`
- 错误消息：`ConstraintViolation: BEFORE_DOC_UPDATE check failed`

---

### 2.2 AFTER_DOC_UPDATE - 文档更新后置处理

**Trigger**: `AFTER_DOC_UPDATE`

**Action**: `REFRESH_INDEX_CACHE`

**Description**: 文档更新后必须刷新 Agent 索引缓存，确保索引与文档保持同步。

**Refresh Logic**:
```python
def _handle_after_doc_update(self, doc_id: str) -> None:
    # 1. 标记缓存为过期
    self._index_cache_expired = True

    # 2. 异步刷新（不阻塞主流程）
    asyncio.create_task(self._refresh_index_cache_async())

    # 3. 记录审计日志
    self._log_audit_event(
        event_type="DOC_UPDATED",
        doc_id=doc_id,
        timestamp=time.time()
    )

    print(f"✅ 文档 {doc_id} 已更新，索引缓存刷新中...")
```

**Guarantee**:
- ✅ 索引缓存 TTL 最大 3600 秒
- ✅ 文档更新后 5 秒内开始刷新
- ✅ 刷新失败自动重试 3 次

---

### 2.3 LOW_ALIGNMENT_RATE - 低对齐率保护

**Trigger**: `LOW_ALIGNMENT_RATE`

**Action**: `BLOCK_DOC_DELETION`

**Threshold**: `70.0` (70%)

**Description**: 当对齐率低于 70% 时，禁止删除文档，防止文档基因组损坏。

**Protection Logic**:
```python
def _check_low_alignment_rate(self) -> None:
    alignment_rate = self._get_current_alignment_rate()

    if alignment_rate < 70.0:
        # 1. 发出警告
        print(f"⚠️ 警告：对齐率 {alignment_rate:.1f}% < 70%")

        # 2. 阻止删除操作
        if self._current_operation == "DELETE":
            raise ConstraintViolationError(
                f"对齐率过低 ({alignment_rate:.1f}%)，禁止删除文档。"
                f"请先修复文档-代码对齐问题。"
            )

        # 3. 建议修复操作
        print(f"💡 建议：运行 `python -m docs.tools.cli scan` 查看对齐问题")
```

**Recovery**:
- 对齐率恢复到 70%+ → 自动解除保护
- 可通过 `LogosController.force_unlock()` 紧急解锁（需 Prime 权限）

---

## 3. 数据不变量 (Data Invariants)

### 3.1 文档基因组完整性

**Required Fields**:
- ✅ 每个文档必须有唯一的 `doc_id`
- ✅ 每个文档必须有 `doc_type`（8 种核心类型之一）
- ✅ 每个文档必须有 `created_at` 和 `updated_at` 时间戳

**Valid Ranges**:
- `alignment_rate` ∈ [0.0, 100.0]
- `index_cache_ttl` ∈ [60, 86400] 秒
- `doc_count` ≥ 1（至少有一个 MetaDoc）

---

### 3.2 索引缓存 freshness

**Invariant**: `index_cache_age < max_ttl`

**Default TTL**: 3600 秒（1 小时）

**Refresh Policy**:
- 文档更新 → 立即刷新
- 定时刷新 → 每小时自动刷新
- 按需刷新 → 可调用 `AgentIndexProvider.refresh()`

---

## 4. AI 指令集 (AI Instruction Set)

作为附身或自主 Agent，你读取此细胞膜后必须产生以下物理响应：

### 4.1 [权限自检]
- 检查你的 `Agent_ID` 是否在膜定义的 `Authorized_Callers` 列表中
- 默认：所有 Agent 可调用 `get_index`，仅 Prime 可调用 `update_doc`

### 4.2 [前置校验]
- 在修改任何文档前，必须在你的输出中显式包含 `PRE-EXEC-CHECK: BEFORE_DOC_UPDATE PASSED`
- 必须先调用 `AlignmentEngine.scan()` 检查对齐率

### 4.3 [协议调用]
- 严禁直接 `Write`/`Edit` 绕过膜，必须通过 `DocGenomeManager.update_doc()` 进行交互
- 索引查询必须通过 `AgentIndexProvider.get_*()` 进行

---

## 5. 异常处理 (Exception Handling)

### 5.1 ConstraintViolationError

**Code**: `CONSTRAINT_VIOLATION`

**Message Format**:
```
ConstraintViolation: {trigger_name} check failed
  Reason: {detailed_reason}
  Suggestion: {recovery_action}
```

**Example**:
```
ConstraintViolation: LOW_ALIGNMENT_RATE check failed
  Reason: Alignment rate 65.2% < threshold 70.0%
  Suggestion: Run `python -m docs.tools.cli scan` to view alignment issues
```

---

*“模糊的文档是熵的温床，精确的契约是生命的盔甲。”*

**[@Kiro 签名]**
Version: 1.0.0
Date: 2026-03-05
Status: ACTIVE
