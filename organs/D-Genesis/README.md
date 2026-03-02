---
Type: Domain
Status: Production
Version: 1.0.0
Owner: @Prime
Layer: D
Constraint: [!!] Evolution_Control
Summary: '创生器官 - 负责系统的演化和创造'
Tags:
- evolution
- genesis
---

# D-Genesis - 萌发演化域

## 0. 形式化摘要 ≝

```logic
Genesis_System(Ω) :
    Define(Chakras) : 6 {Init, Load, Activate, Bootstrap, Start, Ready}
    Define(DNA_Seed) : "nucleus/Z-Core/L0-Genome/"
    Define(Archetype_Library) : "nucleus/Z-Spore/archetypes/"
    Define(Evolution_Tracking) : History_Log(Versions)
    Validate(Bootstrap) : ∀ chakra ∈ Chakras: Execute(chakra) in Order → SystemReady
    Validate(Distillation) : ∀ asset ∈ Assets: IsReusable(asset) → ExtractArchetype(asset)
    Validate(Recombination) : ∀ genes ∈ DNA: Optimize(genes) ∧ Verify(genes) → Apply(genes)
□ (Self_Evolution ↔ ∃ generation_n, generation_{n+1}: Fitness(gen_{n+1}) > Fitness(gen_n))
Constraint: "[!!]" (Evolution_Control: Controlled mutations, rollback capability)
```

## 1. 约束矩阵

| 约束维度 | 约束条件 | 优先级 | 处理策略 |
|---------|---------|-------|---------|
| 自举流程 | 六轮脉动启动 | P0 | 顺序执行 |
| 基因加载 | DNA 种子完整性 | P0 | 校验验证 |
| 原型萃取 | 可复用性识别 | P1 | 自动提取 |
| 基因重组 | 安全优化 | P1 | 校验后应用 |
| 演化追踪 | 版本历史记录 | P1 | 支持回滚 |

## 📋 概述

D-Genesis 是 B-OS 系统的萌发演化域，负责系统自举、原型萃取、基因重组和演化追踪。该域实现从 DNA 种子启动整个系统的 Bootstrap 机制、从运行资产提取可复用原型的 Distiller、以及基因重组和优化引擎，确保 B-OS 系统能够自演化和持续进化。

### 核心职责

- **系统自举**: 从 DNA 种子加载遗传信息并启动整个系统
- **原型萃取**: 从运行资产提取可复用组件原型，归档到原型库
- **基因重组**: 优化和重组系统基因代码，提升系统效率
- **演化追踪**: 记录演化历史和路径，支持回滚和分析

---

## 🏗️ 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    D-Execution Layer                │
│              (organs/D-Execution/organs/)           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Genesis Controller                     │
│              (D-Genesis/organs/)                   │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│    Organ Incubator     │ │  Archetype Distiller   │
│ (organ_incubator.py)    │ │ (doc_evolution_helper.py)│
└───────────────────────────┘ └───────────────────────────┘
                │                       │
                ▼                       ▼
┌────────────────────────────────────────────────────────────┐
│       Live Assets + DNA Library + Archetype Library     │
│                  Running Code + Z-Spore/dna/      │
└────────────────────────────────────────────────────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **GenesisController** | `D-Genesis/organs/main_controller.py` | 域入口，协调演化组件 |
| **OrganIncubator** | `D-Genesis/organs/organ_incubator.py` | 器官孵化器，代码生成 |
| **ArchetypeDistiller** | `D-Genesis/organs/doc_evolution_helper.py` | 原型萃取，去状态化 |
| **GeneStitcher** | 基因重组引擎（待实现） |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from organs.D_Genesis.main_controller import GenesisController
from organs.D_Genesis.organ_incubator import OrganIncubator
```

### 2. 初始化演化控制器

```python
# 初始化演化控制器
genesis = GenesisController()

# 获取当前演化状态
status = genesis.get_status()
print(f"演化状态: {status}")
```

### 3. 器官孵化

```python
# 孵化新器官（在指定脉轮）
result = genesis.incubate_organ(
    chakra="immune",
    organ_name="antivirus_guard",
    purpose="检测并阻止恶意代码执行",
    code_template="""
)

print(f"孵化结果: {result}")
```

### 4. 原型萃取

```python
# 从运行资产提取原型
archetypes = genesis.extract_archetypes()
print(f"提取的 原型数量: {len(archetypes)}")

# 查看原型详情
for name, archetype in archetypes.items():
    print(f"- {name}: {archetype.get('description', 'N/A')}")
```

### 5. 基因重组

```python
# 执行基因重组优化
result = genesis.recombine_genes()
print(f"重组结果: {result}")
```

---

## 📚 API 文档

### GenesisController

管理萌发演化域的启动和演化过程。

```python
class GenesisController(BaseMembrane):
    def __init__(self) -> None:
        """初始化演化控制器"""

    def get_status(self) -> dict[str, Any]:
        """获取当前演化状态

        Returns:
            状态字典，包含启动状态、演化次数等
        """

    def incubate_organ(self, chakra: str, organ_name: str, purpose: str, code_template: str = "") -> dict[str, Any]:
        """孵化新的器官

        Args:
            chakra: 脉轮名称（immune, economy, memory, immunity, genesis, excretion）
            organ_name: 器官名称
            purpose: 器官目的
            code_template: 初始代码模板

        Returns:
            孵化结果字典
        """

    def extract_archetypes(self) -> dict[str, dict]:
        """从运行资产提取可复用原型

        Returns:
            原型字典，key 为原型名称
        """

    def recombine_genes(self) -> dict[str, Any]:
        """重组和优化系统基因

        Returns:
            重组结果字典
        """

    def get_evolution_history(self, limit: int = 10) -> list[dict]:
        """查询演化历史

        Args:
            limit: 返回的记录数量限制

        Returns:
            演化历史记录列表
        """

    def validate_internal_state(self) -> bool:
        """校验演化域内部状态

        Returns:
            状态正常返回 True
        """
```

### OrganIncubator

B-OS 器官孵化器，负责代码生成和部署。

```python
class OrganIncubator:
    def __init__(self, agent_id: str = "@Sage"):
        """初始化孵化器

        Args:
            agent_id: 负责孵化的 Agent ID（默认 @Sage）
        """

    def incubate_organ(self, chakra: str, organ_name: str, purpose: str, code_template: str = "") -> dict[str, Any]:
        """孵化新的器官

        Args:
            chakra: 脉轮名称（immune, economy, memory, immunity, genesis, excretion）
            organ_name: 器官名称
            purpose: 器官目的
            code_template: 初始代码模板

        Returns:
            孵化结果字典
        """

    def commit_organ(self, chakra: str, organ_name: str, code: str) -> bool:
        """提交器官代码到版本库

        Args:
            chakra: 脉轮名称
            organ_name: 器官名称
            code: 完整的器官代码

        Returns:
            提交成功返回 True
        """
```

### ArchetypeDistiller

从运行资产提取可复用组件原型。

```python
class ArchetypeDistiller:
    def __init__(self, live_assets_dir: str = None):
        """初始化原型萃取器

        Args:
            live_assets_dir: 运行资产目录
        """

    def extract_archetypes(self) -> dict[str, dict]:
        """从运行资产提取可复用原型

        Returns:
            原型字典，key 为原型名称，value 为原型详情
        """

    def distill_archetype(self, component_path: str) -> dict[str, Any]:
        """从单个组件文件萃取原型

        Args:
            component_path: 组件文件路径

        Returns:
            萃取的原型信息
        """

    def archive_archetype(self, archetype_data: dict[str, Any]) -> bool:
        """将萃取的原型归档到原型库

        Args:
            archetype_data: 原型数据字典

        Returns:
            归档成功返回 True
        """

    def deactivate_archetype(self, archetype_name: str) -> bool:
        """停用指定原型

        Args:
            archetype_name: 原型名称

        Returns:
            停用成功返回 True
        """
```

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `genesis` | 演化域 | `bos://genesis/status` |

### Genesis URI

```python
# 查询演化状态
bos://genesis/status

# 孵化新器官
bos://genesis/incubate/organ
POST Body: {
    "chakra": "immune",
    "organ_name": "antivirus_guard",
    "purpose": "检测并阻止恶意代码执行"
}

# 提取原型
bos://genesis/archetypes/extract

# 提交器官
bos://genesis/organ/commit
POST Body: {
    "chakra": "immune",
    "organ_name": "antivirus_guard",
    "code": "# 完整的器官代码"
}

# 查询演化历史
bos://genesis/history?limit=10
```

---

## 📦 配置管理

### 脉轮配置

```python
# 脉轮定义
CHAKRAS = {
    "immune": "免疫域 - 安全防护和威胁检测",
    "economy": "能量域 - EU 账本和 Nectar 奖励",
    "memory": "记忆域 - 多模态记忆聚合与遗忘",
    "immunity": "免疫域 - 安全审计和沙盒隔离",
    "genesis": "演化域 - 系统自举和基因重组",
    "excretion": "排泄域 - 归档、垃圾回收和知识蒸馏"
}
```

### 演化参数

```python
# DNA 种子路径
DNA_SEED_PATH = "nucleus/Z-Spore/dna/seed_dna.json"

# 原型库路径
ARCHETYPE_LIBRARY = "nucleus/Z-Spore/archetypes/"

# 运行资产目录
LIVE_ASSETS_DIR = "organs/"
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 GenesisController
python3 D-Genesis/tests/test_genesis_controller.py

# 测试 OrganIncubator（需要补充）
# python3 D-Genesis/tests/test_organ_incubator.py

# 测试 ArchetypeDistiller（需要补充）
# python3 D-Genesis/tests/test_archetype_distiller.py
```

### 测试覆盖率

- **GenesisController**: 需要补充测试文件

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| 脉轮数量 | 6 个 |
| 器官数量 | 待统计 |
| 原型数量 | 待统计 |
| 演化历史容量 | 可配置 |

---

## 🔧 故障排查

### 孵化失败

```python
# 检查 DNA 种子完整性
import json
with open("nucleus/Z-Spore/dna/seed_dna.json") as f:
    dna = json.load(f)
    print(f"DNA 种子版本: {dna.get('version', 'N/A')}")

# 检查运行资产
import os
assets_dir = "organs/"
if os.path.exists(assets_dir):
    files = os.listdir(assets_dir)
    print(f"运行资产数量: {len(files)}")
```

### 原型萃取失败

```python
# 手动萃取原型
genesis = GenesisController()
archetypes = genesis.extract_archetypes()
print(f"提取的 原型: {list(archetypes.keys())}")
```

---

## 📖 相关文档

- [演化完整性协议](./rules/evolution_integrity_protocol.md)
- [测试套件](./tests/)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展

---

## 📄 许可证

B-OS Internal Use Only

---

**[@Claude-Code 签名]**
Version: 1.0.0
Date: 2026-03-02
Status: Production Ready
