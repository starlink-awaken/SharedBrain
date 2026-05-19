---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS M1-M2 详细执行计划

> **当前性说明**: 这是一份 2026-04-01 的执行计划快照。文中的 `46` 个架构违规、未完成 checklist 和部分草案命名，已经与当前仓库 `HEAD` 不完全一致。
>
> **使用方式**: 仅作为历史计划与目标背景使用；判断当前状态时，请结合 `docs/99-internal/04-archive/week1/progress_tracker.md`、`week2-completion-report.md`、`python3 bin/validate_layer_isolation.py --strict` 和实际代码树。

**版本**: v11.0-alpha  
**周期**: 2026-04-01 至 2026-05-31 (8周)  
**负责人**: Architect (技术产品总监)  
**状态**: PLANNING → EXECUTION

---

## 执行摘要

### M1 目标 (Week 1-4): 架构合规 100%
- 修复46个架构层违规
- 建立架构CI检查
- 完善Facade覆盖

### M2 目标 (Week 5-8): 类型安全 50%
- 类型覆盖率 30% → 50%
- mypy严格模式集成
- 核心模块类型化

### 成功标准
- [ ] 架构评分 70 → 90+
- [ ] 零架构层违规
- [ ] 类型覆盖率 50%
- [ ] CI 100%通过

---

## 第一周 (Week 1): 架构审计与规划

### Day 1-2: 现状深度审计

#### 任务 1.1: 架构违规详细分析
**负责人**: Architect + 2名高级工程师  
**时间**: 2天  
**输出**: 《架构违规详细报告》

```bash
# 执行完整架构扫描
python3 bin/validate_layer_isolation.py --format json > docs/99-internal/04-archive/week1/audit_raw.json

# 分类违规类型
python3 tools/architecture/check_imports.py --categorize > docs/99-internal/04-archive/week1/violations_by_type.md

# 生成违规热力图
python3 -c "
import json
with open('docs/99-internal/04-archive/week1/audit_raw.json') as f:
    data = json.load(f)
# 按目录统计
by_dir = {}
for v in data.get('violations', []):
    dir = v['file'].split('/')[0]
    by_dir[dir] = by_dir.get(dir, 0) + 1
print(json.dumps(by_dir, indent=2))
" > docs/99-internal/04-archive/week1/violations_by_directory.json
```

**交付物**:
- `docs/99-internal/04-archive/week1/architecture_violations_detailed.md` - 每个违规的详细说明
- `docs/99-internal/04-archive/week1/violations_by_severity.md` - 按严重程度分类
- `docs/99-internal/04-archive/week1/fix_priority_matrix.md` - 修复优先级矩阵

#### 任务 1.2: Facade 缺口分析
**负责人**: 架构师  
**时间**: 1天  
**输出**: 《Facade覆盖缺口报告》

```python
# facade_gap_analysis.py
missing_facades = {
    'Z-Spore': ['DNA', 'Archetypes', 'Engine'],
    'Z-Core': ['Genome', 'Intent', 'Law'],
    'Access Patterns': {
        'Direct nucleus.Z_Core imports in organs': 23,
        'Direct nucleus.Z_Spore imports in organs': 18,
        'Missing facade methods': 15
    }
}
```

### Day 3-4: 修复方案设计

#### 任务 1.3: 制定修复策略
**负责人**: Architect  
**时间**: 2天  
**输出**: 《架构修复技术方案》

**修复策略**:
```
策略A: Facade 适配 (推荐用于80%的违规)
- 创建新的 Facade 方法
- 保持向后兼容
- 工作量: 中
- 风险: 低

策略B: BOS-URI 调用 (推荐用于跨域调用)
- 使用 bos:// 协议
- 异步调用
- 工作量: 高
- 风险: 中

策略C: 代码重构 (仅用于严重违规)
- 重构调用链
- 工作量: 很高
- 风险: 高
```

#### 任务 1.4: 创建修复任务清单
**负责人**: PM + Tech Lead  
**时间**: 1天  
**输出**: GitHub Issues (46个)

**Issue 模板**:
```markdown
## Architecture Fix: [File] - [Violation Type]

### 违规详情
- **文件**: `organs/D-X/organs/example.py:45`
- **违规**: 直接导入 `nucleus.Z_Core.L0_Genome.path_resolver`
- **规则**: L2层应通过Facade访问L1层
- **严重程度**: 🔴 High

### 修复方案
采用策略A: Facade适配

### 实现步骤
1. [ ] 在 `Z-Microkernel/facades/` 添加 `path_facade.py`
2. [ ] 实现 `resolve_path()` 方法
3. [ ] 替换原文件中的导入
4. [ ] 更新测试
5. [ ] 验证修复

### 验收标准
- [ ] `validate_layer_isolation.py` 通过
- [ ] 单元测试通过
- [ ] 集成测试通过

### 估计工作量
- 开发: 2h
- 测试: 1h
- 文档: 0.5h

**Assignee**: @engineer-name  
**Due Date**: Week 2 Day 3
```

### Day 5: Week 1 评审

#### 任务 1.5: 架构修复计划评审会
**参与者**: 全团队  
**时间**: 2小时  
**议程**:
1. 审计结果展示 (30min)
2. 修复方案评审 (45min)
3. 任务分配 (30min)
4. 风险评估 (15min)

**输出**:
- 确认的修复计划
- 任务分配表
- 风险缓解措施

---

## 第二周 (Week 2): 核心 Facade 开发

### Day 1-2: 基础 Facade 实现

#### 任务 2.1: DNA Facade
**负责人**: 工程师A  
**文件**: `nucleus/Z-Microkernel/facades/dna_facade.py`

```python
"""
DNA Facade - Safe L0 DNA access for L2 organs.
"""
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from typing import Any

class DNAFacade(BaseMembrane):
    """
    Facade for accessing Z-Spore DNA from L2 organs.
    
    Authority: nucleus/Z-Microkernel/facades/dna_facade.py
    Layer: L3
    """
    
    async def get_constant(self, name: str) -> Any:
        """
        Get a DNA constant by name.
        
        Args:
            name: Constant name (e.g., 'BOS_VERSION')
            
        Returns:
            Constant value
            
        Example:
            >>> facade = DNAFacade()
            >>> version = await facade.get_constant('BOS_VERSION')
        """
        result = await self.call_uri(
            "bos://Z-Spore/dna/get",
            {"name": name}
        )
        return result.get("value")
    
    async def get_archetype(self, archetype_id: str) -> dict:
        """Get archetype definition by ID."""
        result = await self.call_uri(
            "bos://Z-Spore/archetype/get",
            {"id": archetype_id}
        )
        return result

dna_facade = DNAFacade()
```

**测试**:
```python
# tests/unit/nucleus/Z-Microkernel/facades/test_dna_facade.py
import pytest
from nucleus.Z_Microkernel.facades.dna_facade import DNAFacade

class TestDNAFacade:
    @pytest.mark.asyncio
    async def test_get_constant(self):
        facade = DNAFacade()
        version = await facade.get_constant('BOS_VERSION')
        assert isinstance(version, str)
        assert len(version.split('.')) == 3  # semver
    
    @pytest.mark.asyncio
    async def test_get_constant_invalid(self):
        facade = DNAFacade()
        with pytest.raises(ValueError):
            await facade.get_constant('INVALID_CONSTANT')
```

#### 任务 2.2: Path Facade
**负责人**: 工程师B  
**文件**: `nucleus/Z-Microkernel/facades/path_facade.py`

```python
"""Path Facade - Safe path resolution."""
from pathlib import Path
from typing import Optional

class PathFacade:
    """Facade for path resolution operations."""
    
    def resolve(self, path: str, base: Optional[str] = None) -> Path:
        """Resolve path relative to base or project root."""
        ...
    
    def validate(self, path: str) -> bool:
        """Validate path is within allowed boundaries."""
        ...
```

#### 任务 2.3: Config Facade
**负责人**: 工程师C  
**文件**: `nucleus/Z-Microkernel/facades/config_facade.py`

```python
"""Config Facade - Safe configuration access."""
from typing import Any, Optional

class ConfigFacade:
    """Facade for accessing system configuration."""
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        ...
    
    async def get_section(self, section: str) -> dict:
        """Get configuration section."""
        ...
```

### Day 3-4: 批量修复导入违规

#### 任务 2.4: 修复第一批违规 (15个)
**负责人**: 3名工程师并行  
**方法**: 使用 Facade 替换直接导入

**脚本辅助**:
```python
# tools/refactoring/fix_imports_batch.py
import re
from pathlib import Path

def fix_import(file_path: Path, old_import: str, new_import: str):
    content = file_path.read_text()
    content = content.replace(old_import, new_import)
    file_path.write_text(content)

# 批量修复
fixes = [
    {
        'pattern': r'from nucleus\.Z_Core\.L0_Genome\.path_resolver import',
        'replacement': 'from nucleus.Z_Microkernel.facades.path_facade import resolve_path'
    },
    # ... 更多规则
]
```

**质量控制**:
```bash
# 每修复一个文件立即验证
python3 bin/validate_layer_isolation.py --file fixed_file.py
python3 -m pytest tests/unit/path/to/test.py -v
```

### Day 5: Week 2 检查点

#### 任务 2.5: 进度评审
- 完成的 Facade: 3个
- 修复的违规: 15个
- 剩余违规: 31个

**调整计划** (如需要):
- 如果进度落后，增加人力
- 如果遇到技术障碍，升级至 Architect

---

## 第三周 (Week 3): 批量修复与测试

### Day 1-3: 修复剩余违规

#### 任务 3.1: 修复第二批违规 (20个)
**负责人**: 全工程团队  
**目标**: 每天修复 7个

**工作模式**:
```
Morning Standup (9:00):
- 每人认领 2-3个违规
- 确认修复方案
- 预估完成时间

Afternoon Sync (16:00):
- 进度更新
- 问题升级
- 协助阻塞
```

#### 任务 3.2: 复杂违规专项攻坚
**负责人**: Architect + 高级工程师  
**处理**: 需要重构的复杂情况

### Day 4-5: 全面测试

#### 任务 3.3: 架构合规测试
```bash
# 完整扫描
python3 bin/validate_layer_isolation.py --strict
# 期望输出: ✅ 0 violations found
```

#### 任务 3.4: 回归测试
```bash
# 单元测试
python3 -m pytest tests/unit/ -q --timeout=60

# 集成测试
python3 -m pytest tests/integration/ -q --timeout=120

# 架构测试
python3 -m pytest tests/architecture/ -v
```

---

## 第四周 (Week 4): CI 集成与文档

### Day 1-2: CI/CD 集成

#### 任务 4.1: 架构检查 CI
**文件**: `.github/workflows/architecture.yml`

```yaml
name: Architecture Compliance

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  architecture:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.13'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Check layer violations
        run: |
          python3 bin/validate_layer_isolation.py --strict --format json > violations.json
          if [ -s violations.json ]; then
            echo "❌ Architecture violations found:"
            cat violations.json
            exit 1
          fi
          echo "✅ No architecture violations"
      
      - name: Check import patterns
        run: |
          if grep -r "from nucleus.Z_Core" organs/ --include='*.py'; then
            echo "❌ Direct Z_Core imports found in organs"
            exit 1
          fi
          echo "✅ No direct Z_Core imports"
      
      - name: Generate report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: architecture-report
          path: architecture_report.md
```

#### 任务 4.2: Pre-commit Hook
**文件**: `.pre-commit-config.yaml` (更新)

```yaml
repos:
  # ... existing repos ...
  
  - repo: local
    hooks:
      - id: architecture-check
        name: Architecture Compliance Check
        entry: python3 bin/validate_layer_isolation.py
        language: system
        pass_filenames: false
        always_run: true
```

### Day 3-4: 文档更新

#### 任务 4.3: 架构规范文档
**文件**: `docs/02-developers/02-architecture/architecture-compliance.md`

```markdown
# 架构合规指南

## 层级规则

### L2 (Organs) → L1 (Z-Spore)
必须通过 Facade:
```python
# ✅ 正确
from nucleus.Z_Microkernel.facades.dna_facade import dna_facade
value = await dna_facade.get_constant('KEY')

# ❌ 错误
from nucleus.Z_Spore.dna.constants import CONSTANTS
value = CONSTANTS['KEY']
```

### L2 (Organs) → L0 (Z-Core)
必须通过 BOS-URI:
```python
# ✅ 正确
result = await self.call_uri("bos://Z-Core/law/check", {...})

# ❌ 错误
from nucleus.Z_Core.L2_Law.rules import check_rule
check_rule(...)
```

## 常见违规及修复

| 违规类型 | 示例 | 修复方案 |
|----------|------|----------|
| 直接导入 | `from nucleus.Z_Core import X` | 使用 Facade |
| 跨层访问 | `Z_Spore.dna.get()` | 通过 BOS-URI |
| 绕过 Facade | 直接实例化 L0 类 | 使用提供的 Facade 实例 |

## 检查工具

```bash
# 检查所有文件
python3 bin/validate_layer_isolation.py

# 检查特定文件
python3 bin/validate_layer_isolation.py --file path/to/file.py

# 严格模式 (CI使用)
python3 bin/validate_layer_isolation.py --strict
```
```

#### 任务 4.4: Facade API 文档
为每个新 Facade 生成 API 文档

### Day 5: M1 评审与庆祝

#### 任务 4.5: M1 里程碑评审会
**参与者**: 全团队 + 利益相关者  
**时间**: 2小时

**议程**:
1. M1 成果展示 (30min)
   - 修复的46个违规
   - 新增的3个 Facade
   - CI/CD 集成
2. 质量指标汇报 (15min)
   - 架构评分: 70 → 90
   - 测试通过率: 100%
   - 文档完整性
3. M2 计划预览 (30min)
4. 团队庆祝 (15min) 🎉

**输出**:
- M1 完成报告
- M2 计划确认
- 团队认可

---

## 第五周 (Week 5): 类型系统基础

### Day 1: 类型现状审计

#### 任务 5.1: 类型覆盖率基线
```bash
# 安装 mypy
pip install mypy

# 生成覆盖率报告
mypy nucleus/ organs/ --ignore-missing-imports \
  --linecount-report week5/ \
  --json > week5/typing_baseline.json

# 分析
python3 -c "
import json
with open('week5/typing_baseline.json') as f:
    data = json.load(f)
# 统计
"
```

**目标模块**:
- `nucleus/Z_Microkernel/` (优先级: 🔴 高)
- `organs/D_Execution/` (优先级: 🔴 高)
- `organs/D_Memory/` (优先级: 🟡 中)

#### 任务 5.2: mypy 配置
**文件**: `mypy.ini`

```ini
[mypy]
python_version = 3.13
strict = True
warn_return_any = True
warn_unused_configs = True
ignore_missing_imports = True

# 逐步启用
[mypy-nucleus.Z_Microkernel.*]
disallow_untyped_defs = True

[mypy-organs.D_Execution.*]
disallow_untyped_defs = True

[mypy-organs.D_Memory.*]
disallow_untyped_defs = True

# 暂时豁免旧代码
[mypy-organs.D_Genesis.*]
ignore_errors = True
```

### Day 2-3: 核心类型定义

#### 任务 5.3: BaseMembrane 类型化
**文件**: `nucleus/Z_Microkernel/organs/base_membrane.py`

```python
"""
BaseMembrane with full type annotations.
"""
from __future__ import annotations
from typing import Any, Optional, Dict, List, Protocol, runtime_checkable
from abc import ABC, abstractmethod

@runtime_checkable
class MembraneInterface(Protocol):
    """Protocol for membrane implementations."""
    
    async def call_uri(
        self, 
        uri: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        ...

class BaseMembrane(ABC):
    """
    Abstract base class for all organs.
    
    Type: Base
    Status: ACTIVE
    Version: 2.0.0
    """
    
    def __init__(self, organ_id: str, config: Optional[Dict[str, Any]] = None) -> None:
        self.organ_id: str = organ_id
        self.config: Dict[str, Any] = config or {}
        self._initialized: bool = False
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the organ. Must be implemented by subclasses."""
        raise NotImplementedError
    
    async def call_uri(
        self, 
        uri: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make a BOS-URI call.
        
        Args:
            uri: BOS-URI (e.g., 'bos://D-Memory/fact/query')
            params: Optional parameters
            
        Returns:
            Response dictionary
            
        Raises:
            URIError: If URI is invalid
            TimeoutError: If call times out
        """
        params = params or {}
        # Implementation...
        return {"status": "success", "data": {}}
```

#### 任务 5.4: 共享类型定义
**文件**: `nucleus/shared/types.py`

```python
"""
Shared type definitions for B-OS.
"""
from typing import TypeVar, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Generic types
T = TypeVar('T')
JSON = Dict[str, Any]

# BOS-URI
BOSURI = str  # Format: bos://domain/resource/action

# Task types
class TaskStatus(Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class TaskResult:
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    duration_ms: Optional[int] = None

# EU types
EU = float  # Energy Unit

@dataclass
class EUToken:
    amount: EU
    source: str
    timestamp: str
```

### Day 4-5: 批量类型添加

#### 任务 5.5: Facade 类型化
为 Week 2 创建的 Facade 添加完整类型:

```python
# nucleus/Z_Microkernel/facades/dna_facade.py
from typing import Any, Dict, Optional

class DNAFacade(BaseMembrane):
    async def get_constant(self, name: str) -> Any: ...
    async def get_archetype(self, archetype_id: str) -> Dict[str, Any]: ...
```

---

## 第六周 (Week 6): 批量类型化

### Day 1-3: D-Execution 类型化

#### 任务 6.1: Task Manager 类型化
**文件**: `organs/D_Execution/organs/task_manager.py`

```python
from typing import List, Optional, Callable, AsyncIterator
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Task:
    task_id: str
    intent: str
    status: TaskStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[TaskResult] = None
    worker_id: Optional[str] = None
    priority: int = 5
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []

class TaskManager:
    """Manages task lifecycle."""
    
    def __init__(self) -> None:
        self._tasks: Dict[str, Task] = {}
        self._callbacks: List[Callable[[Task], None]] = []
    
    async def submit(
        self, 
        intent: str, 
        priority: int = 5,
        tags: Optional[List[str]] = None
    ) -> Task:
        """Submit a new task."""
        ...
    
    async def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID."""
        ...
    
    async def list_tasks(
        self, 
        status: Optional[TaskStatus] = None,
        limit: int = 100
    ) -> List[Task]:
        """List tasks with optional filter."""
        ...
```

#### 任务 6.2: Worker Pool 类型化
**文件**: `organs/D_Execution/organs/worker_pool.py`

```python
from typing import Set, Dict, Protocol

class WorkerInterface(Protocol):
    worker_id: str
    capabilities: Set[str]
    
    async def execute(self, task: Task) -> TaskResult: ...

class WorkerPool:
    def __init__(self) -> None:
        self._workers: Dict[str, WorkerInterface] = {}
        self._available: Set[str] = set()
    
    def register(self, worker: WorkerInterface) -> None: ...
    def unregister(self, worker_id: str) -> None: ...
    async def assign_task(self, task: Task) -> Optional[str]: ...
```

### Day 4-5: 测试与验证

#### 任务 6.3: mypy CI 集成
**更新**: `.github/workflows/ci.yml`

```yaml
      - name: Type Check with mypy
        run: |
          mypy nucleus/Z_Microkernel/ organs/D_Execution/ \
            --ignore-missing-imports \
            --show-error-codes
```

#### 任务 6.4: 覆盖率测量
```bash
# 生成类型覆盖率报告
mypy nucleus/ organs/ --linecount-report week6/

# 计算覆盖率
python3 tools/typing_coverage.py --report week6/
```

---

## 第七周 (Week 7): 复杂类型与边界情况

### Day 1-2: 复杂类型场景

#### 任务 7.1: 泛型和协变/逆变
```python
from typing import TypeVar, Generic, Callable

T = TypeVar('T')
T_co = TypeVar('T_co', covariant=True)

class Result(Generic[T_co]):
    """Generic result type."""
    
    def __init__(self, value: T_co, error: Optional[str] = None) -> None:
        self.value: T_co = value
        self.error: Optional[str] = error
    
    def map(self, fn: Callable[[T_co], R]) -> Result[R]:
        """Map over successful result."""
        if self.error:
            return Result(None, self.error)  # type: ignore
        return Result(fn(self.value))
```

#### 任务 7.2: 异步类型
```python
from typing import AsyncIterator, Awaitable

class EventStream:
    async def events(self) -> AsyncIterator[Event]:
        ...
    
    async def process(self, handler: Callable[[Event], Awaitable[None]]) -> None:
        async for event in self.events():
            await handler(event)
```

### Day 3-4: 遗留代码处理

#### 任务 7.3: 渐进式类型化策略
对于暂时无法类型化的代码:

```python
# type: ignore[reason] 标记
# 例如:
def legacy_function(data):  # type: ignore[no-untyped-def]
    """Legacy function, will be typed in future."""
    pass

# 或者使用 Any
def flexible_function(data: Any) -> Any:
    """Function that accepts any type."""
    return data
```

#### 任务 7.4: 类型存根文件
为第三方库创建 `.pyi` 文件:

```python
# stubs/external_library.pyi
def external_function(x: int) -> str: ...
```

### Day 5: Week 7 检查点

#### 覆盖率检查
- 目标: 40%
- 实际: ___%
- 差距分析

---

## 第八周 (Week 8): 最终冲刺与验收

### Day 1-3: 最后冲刺

#### 任务 8.1: 完成剩余类型化
集中火力完成:
- D_Memory 核心模块
- 剩余的 Facade
- 公共接口

#### 任务 8.2: 类型安全测试
```bash
# 严格模式测试
mypy nucleus/ organs/ --strict --ignore-missing-imports

# 检查未类型化的函数
mypy nucleus/ organs/ --disallow-untyped-defs 2>&1 | grep "Function is missing a type annotation"
```

### Day 4: 文档与工具

#### 任务 8.3: 类型系统文档
**文件**: `docs/02-developers/05-reference/type-system-guide.md`

```markdown
# B-OS 类型系统指南

## 快速开始

### 添加类型到现有函数

```python
# 之前
def process_data(data, config=None):
    return data.process(config or {})

# 之后
from typing import Any, Dict, Optional

def process_data(
    data: DataProcessor, 
    config: Optional[Dict[str, Any]] = None
) -> ProcessingResult:
    return data.process(config or {})
```

## 常见模式

### 1. 可选参数
```python
def query(
    filter: str,
    limit: Optional[int] = None
) -> List[Result]: ...
```

### 2. 泛型集合
```python
from typing import List, Dict

def process_batch(items: List[Item]) -> Dict[str, Result]: ...
```

### 3. 异步函数
```python
async def fetch_data(url: str) -> Data: ...
```

## CI 检查

类型检查已集成到 CI:
```bash
mypy nucleus/Z_Microkernel/ organs/D_Execution/
```
```

#### 任务 8.4: IDE 配置指南
**文件**: `.vscode/settings.json` (推荐配置)

```json
{
  "python.analysis.typeCheckingMode": "strict",
  "python.analysis.autoImportCompletions": true,
  "python.analysis.inlayHints.functionReturnTypes": true,
  "python.analysis.inlayHints.variableTypes": true
}
```

### Day 5: M2 评审与规划

#### 任务 8.5: M2 里程碑评审
**参与者**: 全团队  
**议程**:
1. 类型覆盖率汇报 (目标50%, 实际___%)
2. mypy CI 演示
3. 开发者体验反馈
4. M3 计划预览

**输出**:
- M2 完成报告
- 类型覆盖率报告
- M3 计划确认

---

## 风险管理

### 技术风险

| 风险 | 可能性 | 影响 | 缓解措施 |
|------|--------|------|----------|
| 架构修复破坏现有功能 | 中 | 高 | 完整回归测试，分阶段修复 |
| 类型添加引入循环导入 | 中 | 中 | 使用 TYPE_CHECKING 标志 |
| 性能回归 | 低 | 中 | 基准测试，性能监控 |

### 进度风险

| 风险 | 可能性 | 影响 | 缓解措施 |
|------|--------|------|----------|
| 工作量低估 | 高 | 高 | 每日站会，及时调整 |
| 人员变动 | 低 | 中 | 知识文档化，交叉培训 |
| 外部依赖延迟 | 中 | 低 | 提前沟通，替代方案 |

### 缓解计划

**Week 2 检查点**:
- 如果完成<10个违规，增加1名工程师
- 如果遇到技术障碍，立即升级

**Week 6 检查点**:
- 如果类型覆盖<35%，调整范围至核心模块
- 简化非关键模块的类型要求

---

## 成功指标 (KPIs)

### M1 成功标准
- [ ] 架构违规: 46 → 0
- [ ] 架构评分: 70 → 90+
- [ ] CI 通过率: 100%
- [ ] 新增 Facade: 3+
- [ ] 回归测试: 全部通过

### M2 成功标准
- [ ] 类型覆盖率: 30% → 50%
- [ ] mypy CI 集成: 完成
- [ ] 核心模块类型化: 100%
- [ ] 类型文档: 完成
- [ ] 开发者满意度: >8/10

---

## 资源需求

### 人力
- **架构团队**: 3人 (Week 1-4全职, Week 5-8半职)
- **类型化团队**: 3人 (Week 1-4半职, Week 5-8全职)
- **QA**: 1人 (全程)
- **Tech Lead**: 1人 (全程, 解决阻塞)

### 工具
- mypy 类型检查器
- VS Code / PyCharm 类型支持
- GitHub Actions CI 分钟数
- 代码审查工具

### 培训
- Week 5 Day 1: Python 类型系统培训 (2小时)
- Week 5 Day 2: mypy 高级用法 (2小时)
- 持续: 代码审查中的类型指导

---

## 附录

### A. 快速参考卡片

#### 架构修复检查清单
```markdown
- [ ] 识别违规导入
- [ ] 确定修复策略 (Facade/BOS-URI/重构)
- [ ] 实现修复
- [ ] 运行 validate_layer_isolation.py
- [ ] 运行单元测试
- [ ] 更新文档 (如需要)
- [ ] 提交 PR
- [ ] 代码审查
- [ ] 合并到 main
```

#### 类型添加检查清单
```markdown
- [ ] 添加函数签名类型
- [ ] 添加返回值类型
- [ ] 添加参数类型
- [ ] 运行 mypy
- [ ] 修复类型错误
- [ ] 运行单元测试
- [ ] 提交 PR
```

### B. 常见问题 FAQ

**Q: 类型添加是否会影响运行时性能?**  
A: 不会。Python 类型仅在静态检查时使用，运行时忽略。

**Q: 如何处理第三方库没有类型的情况?**  
A: 使用 `ignore_missing_imports = True`，或创建 `.pyi` 存根文件。

**Q: 架构修复期间如何保证功能正常?**  
A: 完整的回归测试套件，每修复一个文件立即验证。

---

**计划版本**: 1.0  
**最后更新**: 2026-04-01  
**下次更新**: Week 2 结束时
