---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# M2 类型安全执行计划

## 目标

- 类型覆盖率: 30% → 50%
- mypy strict mode 启用
- 核心模块完整类型注解

## 当前状态

| 指标 | 当前 | 目标 |
|------|------|------|
| mypy strict | false | **true** |
| disallow_untyped_defs | false | **true** |
| 类型覆盖率 | ~30% | **50%** |

## 执行步骤

### Phase 1: 配置更新 (Day 1)

1. **更新 pyproject.toml mypy 配置**
   ```toml
   [tool.mypy]
   python_version = "3.13"
   strict = true
   disallow_untyped_defs = true
   warn_return_any = true
   warn_unused_configs = true
   ignore_missing_imports = true
   ```

2. **运行 mypy 检查，记录所有错误**
   ```bash
   python3 -m mypy nucleus/Z_Microkernel/ organs/ --ignore-missing-imports > m2/mypy_errors.txt
   ```

### Phase 2: 核心模块类型注解 (Day 2-5)

按优先级修复:

#### P0: Facades 和 Gateways
- `nucleus/Z_Microkernel/facades/path_resolver_facade.py`
- `nucleus/Z_Microkernel/facades/governance_facade.py`
- `nucleus/Z_Microkernel/gateways/spore_gateway.py`

#### P1: 核心接口
- `nucleus/Z_Microkernel/interfaces/`

#### P2: 修复的器官文件
- Week 1 修复的 D-Genesis 文件
- Week 1 修复的 D-Execution 文件

### Phase 3: 验证 (Day 6-7)

1. 运行完整 mypy 检查
2. 验证类型覆盖率
3. 更新 CI 添加 mypy 检查

## 多Agent并行策略

| Agent | 负责模块 | 优先级 |
|-------|----------|--------|
| Agent 1 | Facades | P0 |
| Agent 2 | Gateways | P0 |
| Agent 3 | D-Genesis 修复文件 | P1 |
| Agent 4 | D-Execution 修复文件 | P1 |
| Agent 5 | CI 集成 | P2 |

## 验收标准

- [ ] `mypy --strict` 通过核心模块
- [ ] 类型覆盖率 >= 50%
- [ ] CI 集成 mypy 检查
- [ ] 无新的类型错误引入
