---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Tests 目录架构审计报告

**日期**: 2026-03-07  
**审计范围**: tests/ 目录完整结构  
**目标**: 识别架构违规并制定整理计划

## 发现的问题

### 🔴 严重问题（TL5 - 必须立即修复）

#### 1. 错误的目录命名 - `.py` 后缀目录
**位置**: `tests/organs/`  
**违规**: 多个目录使用 `.py` 后缀命名（如 `arbitrator.py/`, `cognitive_bus.py/`）

**影响**: 
- 违反目录命名规范
- 造成混淆（目录看起来像文件）
- 破坏分形结构

**发现的错误目录**:
```
tests/organs/arbitrator.py/
tests/organs/capability_matcher.py/
tests/organs/capability_registry.py/
tests/organs/cognitive_bus.py/
tests/organs/cognitive_gateway.py/
tests/organs/economic_governor.py/
tests/organs/energy_ledger.py/
tests/organs/execution_coordinator.py/
tests/organs/health_check.py/
tests/organs/immunity_guard.py/
tests/organs/metabolic_lock.py/
tests/organs/nectar_engine.py/
tests/organs/quality_judge.py/
tests/organs/resource_lock.py/
tests/organs/synapse_hub.py/
tests/organs/tool_dispatcher.py/
```

**正确命名**: 应该是 `arbitrator/`, `cognitive_bus/` 等

### 🟡 中等问题（TL3 - 应该修复）

#### 2. 临时文件和缓存未清理
**位置**: 多处  
**违规**: `__pycache__/` 目录和 `.pyc` 文件应该被 .gitignore

**发现的缓存目录**:
- `tests/__pycache__/`
- `tests/architecture/__pycache__/`
- `tests/benchmark/__pycache__/`
- `tests/chaos/__pycache__/`
- `tests/contracts/__pycache__/`
- `tests/e2e/__pycache__/`
- `tests/fixtures/__pycache__/`
- `tests/fuzz/__pycache__/`
- `tests/harness/__pycache__/`
- `tests/integration/__pycache__/`
- `tests/performance/__pycache__/`
- `tests/property/__pycache__/`
- `tests/system/__pycache__/`
- `tests/unit/__pycache__/`
- 以及所有子目录的 `__pycache__/`

#### 3. 测试数据库文件
**位置**: `tests/unit/D-Execution/`  
**违规**: 数据库文件不应该提交到版本控制

**发现的数据库文件**:
```
tests/unit/D-Execution/test_dynamic_tasks.db
tests/unit/D-Execution/test_safety_tasks.db
```

#### 4. 空的 data/ 目录
**位置**: 多处  
**违规**: 空目录不应该存在（除非有 .gitkeep）

**发现的空 data/ 目录**:
```
tests/nucleus/Z-Microkernel/data/
tests/organs/D-Economy/data/
tests/organs/D-Execution/data/
tests/organs/D-Memory/data/
tests/organs/D-Test/data/
tests/organs/arbitrator.py/data/
tests/organs/capability_matcher.py/data/
tests/organs/capability_registry.py/data/
tests/organs/cognitive_bus.py/data/
tests/organs/cognitive_gateway.py/data/
tests/organs/economic_governor.py/data/
tests/organs/energy_ledger.py/data/
tests/organs/execution_coordinator.py/data/
tests/organs/health_check.py/data/
tests/organs/immunity_guard.py/data/
tests/organs/metabolic_lock.py/data/
tests/organs/nectar_engine.py/data/
tests/organs/quality_judge.py/data/
tests/organs/resource_lock.py/data/
tests/organs/synapse_hub.py/data/
tests/organs/tool_dispatcher.py/data/
```

#### 5. 运行时目录
**位置**: `tests/.runtime/`  
**违规**: 运行时目录应该在 .gitignore 中

### 🟢 轻微问题（TL2 - 建议修复）

#### 6. 目录结构不一致
**问题**: 
- `tests/integration/D-Domains/` 使用大写 D 和连字符
- `tests/unit/D-Execution/` 使用大写 D 和连字符
- 但其他地方使用小写和下划线

**建议**: 统一命名规范

#### 7. 测试脚本混在 tools/scripts/ 中
**位置**: `tests/tools/scripts/`  
**问题**: 包含 demo 脚本和测试脚本混合

**发现的文件**:
```
demo_enhanced_uri_router.py
demo_uri_router_metrics.py
test_health_check_smoke.py
test_phase3a_architecture.py
test_phase3b_integration.py
test_uri_router_metrics_simple.py
```

**建议**: demo 脚本应该移到 demos/ 或 examples/

#### 8. 文档文件放错位置
**位置**: `tests/harness/test_fixes_needed.md`  
**问题**: Markdown 文档不应该在测试目录中

## 目录结构分析

### 当前结构
```
tests/
├── __pycache__/              # ❌ 应该被忽略
├── .runtime/                 # ⚠️  运行时目录
├── architecture/             # ✅ 架构测试
├── benchmark/                # ✅ 基准测试
├── chaos/                    # ✅ 混沌测试
├── contracts/                # ✅ 契约测试
├── e2e/                      # ✅ 端到端测试
├── fixtures/                 # ✅ 测试夹具
├── fuzz/                     # ✅ 模糊测试
├── harness/                  # ✅ 测试框架
├── integration/              # ✅ 集成测试
│   ├── D-Domains/           # ⚠️  命名不一致
│   └── mock_tools/          # ✅ Mock 工具
├── nucleus/                  # ✅ 核心测试
│   └── Z-Microkernel/
│       └── data/            # ❌ 空目录
├── organs/                   # ❌ 严重问题
│   ├── *.py/                # ❌ 错误的目录命名
│   ├── D-Economy/           # ✅ 正确命名
│   ├── D-Execution/         # ✅ 正确命名
│   ├── D-Memory/            # ✅ 正确命名
│   └── D-Test/              # ✅ 正确命名
├── performance/              # ✅ 性能测试
├── property/                 # ✅ 基于属性的测试
├── system/                   # ✅ 系统测试
├── tools/                    # ⚠️  工具测试
│   ├── devtools/            # ✅ 开发工具测试
│   └── scripts/             # ⚠️  混合了 demo 和测试
└── unit/                     # ✅ 单元测试
    ├── D-Execution/         # ⚠️  包含 .db 文件
    └── organs/
        └── D-Memory/        # ✅ 正确位置
```

### 理想结构
```
tests/
├── conftest.py              # pytest 配置
├── README.md                # 测试文档
├── INDEX.md                 # 测试索引
├── architecture/            # 架构一致性测试
├── benchmark/               # 性能基准测试
├── chaos/                   # 混沌工程测试
├── contracts/               # 契约测试
├── e2e/                     # 端到端测试
├── fixtures/                # 共享测试夹具
├── fuzz/                    # 模糊测试
├── harness/                 # 测试框架和工具
├── integration/             # 集成测试
│   ├── domains/            # 域集成测试
│   └── mock_tools/         # Mock 工具
├── nucleus/                 # 核心系统测试
│   └── microkernel/        # 微内核测试
├── organs/                  # 器官测试
│   ├── arbitrator/         # ✅ 正确命名
│   ├── cognitive_bus/      # ✅ 正确命名
│   ├── d_economy/          # ✅ 正确命名
│   ├── d_execution/        # ✅ 正确命名
│   ├── d_memory/           # ✅ 正确命名
│   └── ...
├── performance/             # 性能测试
├── property/                # 基于属性的测试
├── system/                  # 系统级测试
├── tools/                   # 工具测试
│   └── devtools/           # 开发工具测试
└── unit/                    # 单元测试
    ├── bin/                # CLI 工具单元测试
    ├── config/             # 配置系统单元测试
    ├── nucleus/            # 核心单元测试
    └── organs/             # 器官单元测试
```

## 整理计划

### Phase 1: 清理临时文件和缓存（立即执行）
1. 删除所有 `__pycache__/` 目录
2. 删除测试数据库文件（`*.db`）
3. 删除空的 `data/` 目录
4. 删除 `.runtime/` 目录

### Phase 2: 修复严重命名问题（高优先级）
1. 重命名所有 `*.py/` 目录为正确的名称
2. 更新相关的导入路径（如果有）

### Phase 3: 统一命名规范（中优先级）
1. 统一使用小写和下划线（snake_case）
2. 重命名 `D-Domains` → `domains` 或 `d_domains`
3. 重命名 `Z-Microkernel` → `microkernel` 或 `z_microkernel`

### Phase 4: 重组文件（低优先级）
1. 移动 demo 脚本到 `demos/` 目录
2. 移动文档文件到 `docs/` 目录
3. 整理 `tools/scripts/` 目录

## 符合的原则

### ✅ 应该遵循的原则

1. **KISS 原则**
   - 简单的目录结构
   - 清晰的命名
   - 最小化嵌套

2. **分形要求**
   - tests/ 结构镜像 src/ 结构
   - `tests/organs/` 对应 `organs/`
   - `tests/nucleus/` 对应 `nucleus/`

3. **架构约束**
   - 测试集中化（所有测试在 tests/ 下）
   - 按测试类型分类（unit, integration, e2e, etc.）
   - 按模块分类（organs, nucleus, etc.）

4. **项目约束**
   - 遵循 Python 命名规范
   - 使用 snake_case 命名
   - 避免特殊字符和空格

## 预期收益

1. **清晰度**: 目录结构一目了然
2. **可维护性**: 易于查找和组织测试
3. **一致性**: 统一的命名规范
4. **合规性**: 符合架构治理规范
5. **性能**: 减少不必要的文件和目录

## 下一步行动

1. 执行 Phase 1（清理）
2. 执行 Phase 2（重命名）
3. 验证测试仍然可以运行
4. 更新文档
5. 提交变更
