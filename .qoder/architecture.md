---
updated_at: 2026-03-13
tags: [architecture, principles, core]
---

# 🏛️ 系统架构原则

> "Good architecture makes the system easy to understand, easy to develop, easy to maintain, and easy to deploy." — Robert C. Martin

**TL;DR**: 四大支柱 - 职责分离、契约驱动、渐进式演进、显式优于隐式

---

## I. 技术栈与边界

| 层级 | 技术选型 | 约束 |
|------|---------|------|
| **后端** | Python 3.13+ / FastAPI | 强类型约束，Pydantic DTO |
| **前端** | TypeScript 5.0+ / React | 类型安全，禁止 any |
| **智能编排** | MCP Protocol / 多智能体 | bos:// URI 路由 |
| **数据持久化** | PostgreSQL / ChromaDB | 关系型 + 向量语义 |

---

## II. 架构四大支柱 (The Four Pillars)

### 1. 坚守职责分离 (Strict Separation of Concerns)

**核心规则：**
- 核心业务层（Domain）绝不能依赖外部框架（Web/DB）
- 依赖必须由外向内（Dependency Rule）
- Organ 必须继承 `BaseMembrane`，禁止裸用

**示例：**
```python
# ❌ WRONG: 业务逻辑依赖 Web 框架
from fastapi import Request
class BusinessLogic:
    def process(self, request: Request): ...

# ✅ CORRECT: 纯业务逻辑，通过 DTO 交互
from pydantic import BaseModel
class ProcessDTO(BaseModel):
    data: str
    
class BusinessLogic:
    def process(self, dto: ProcessDTO): ...
```

### 2. 契约驱动开发 (Contract-Driven Integration)

**核心规则：**
- 跨层调用必须被强类型化（DTO / Pydantic）
- 禁止直接传递 DB Models 或 Raw Dicts
- 跨域能力优先走 `bos://`，不要直接跨域 import

**示例：**
```python
# ❌ WRONG: 传递原始字典
def create_user(data: dict): ...

# ✅ CORRECT: 使用强类型 DTO
from pydantic import BaseModel, EmailStr

class CreateUserRequest(BaseModel):
    email: EmailStr
    name: str
    role: str = "user"

def create_user(request: CreateUserRequest): ...
```

### 3. 渐进式演进 (Evolutionary Design & YAGNI)

**核心规则：**
- 拒绝过度设计。先写能工作的代码
- 发现重复（Rule of Three）再重构
- 多用组合，少用继承
- 不要添加"可能未来需要"的功能

**决策树：**
```
需求来了 → 最简实现 → 测试通过 → 提交
                ↓
         同样逻辑第三次出现？
                ↓
            是 → 重构抽象
            否 → 保持现状
```

### 4. 显式优于隐式 (Explicit > Implicit)

**核心规则：**
- 消除魔法数字和魔法字符串
- 外部调用必须显式处理异常
- 禁止使用全局可变状态
- 配置必须可追溯

**示例：**
```python
# ❌ WRONG: 魔法数字，隐式异常
result = api_call(url)
data = result.json()

# ✅ CORRECT: 命名常量，显式异常处理
from nucleus.Z_Core.exceptions import APIError

TIMEOUT_SECONDS = 30

try:
    response = await api_call(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    data = response.json()
except HTTPError as e:
    raise APIError(f"Failed to fetch: {e}") from e
```

---

## III. 层级依赖箭头

```text
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
  (business)     (routing)              (law)            (genome)
```

**零容忍规则：**
- ❌ 禁止反向导入
- ❌ 禁止删除架构 symlink (`organs/D_*`, `nucleus/Z_*`)
- ❌ 禁止硬编码路径（使用 `bos://` 或相对路径）

---

## IV. 代码优雅检查单 (Elegance Check)

**合并代码前自问：**

1. **架构对齐**: 我的新代码是否让外层逻辑侵入了内层核心？
2. **复杂度控制**: 圈复杂度是否过高？能否拆分降低阅读成本？
3. **可测试性**: 这段逻辑是否容易被单元测试覆盖？
4. **YAGNI**: 我是否添加了当前不需要的"可能有用"的代码？
5. **显式性**: 是否有魔法数字/字符串？异常是否显式处理？

---

## V. 文件组织规范

### 目录结构

```
project/
├── nucleus/           # 微内核、路由、法律层
│   ├── Z-Spore/      # 基因组（不可变核心）
│   ├── Z-Core/       # 法律层（需 RFC + @Prime）
│   └── Z-Microkernel/# 路由层
├── organs/           # 业务域（执行、记忆、治理）
│   ├── D-Gateway/
│   ├── D-Memory/
│   └── D-Governance/
├── bin/              # CLI 工具
├── config/           # 角色、插件配置
├── tests/            # 测试（unit/, integration/）
└── docs/             # 设计、ADR、运维文档
```

### 新文件强制要求

**Python 文件头部 YAML frontmatter：**
```yaml
---
type: Service|Organ|DTO|Exception
layer: L0|L1|L2|L3
domain: shared-brain-bos
status: ACTIVE|DEPRECATED|EXPERIMENTAL
updated: 2026-03-13
---
```

---

## VI. 端口与协议

### 保留端口

| 端口 | 用途 | 协议 |
|------|------|------|
| 7420 | BOS_API_PORT | HTTP/REST |
| 8080 | BOS_HEALTH_PORT | HTTP/Health |
| 7421 | BOS_MCP_SSE_PORT | SSE/MCP |

### bos:// URI 规范

```text
bos://domain/resource/action?params

示例：
bos://D-Memory/store?key=session_001
bos://D-Gateway/node/validate
bos://Z-Microkernel/route?intent=classify
```

---

## VII. 测试金字塔

```
        /\
       /  \      E2E Tests (10%)
      /----\     集成测试，用户旅程
     /      \    
    /--------\   Integration Tests (20%)
   /          \  域间协作，契约测试
  /------------\ 
 /              \ Unit Tests (70%)
/----------------\ 原子测试，AAA 模式
```

**测试文件命名：**
- 根单元测试：`test_m<N>_<feature>.py`
- 集成测试：`test_m<milestone>_<domain>.py`
- 联邦路由测试：`test_m4_federation.py`

---

**参考：**
- SOUL.md - 系统宪法
- docs/20-architecture/ - 架构深潜
- AGENTS.md - 项目导航
