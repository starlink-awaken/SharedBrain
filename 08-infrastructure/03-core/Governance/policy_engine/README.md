---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 08-infrastructure/INDEX.md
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



# OPA/Rego 策略引擎 - SharedBrain 权限管理系统

**版本**: 1.0.0  
**作者**: @Worker-OpenCode  
**日期**: 2026-02-14  
**状态**: ACTIVE

---

## §0 概述

### 策略引擎是什么

OPA/Rego 策略引擎是 SharedBrain 治理系统的核心组件，负责实时验证所有治理活动的权限合规性。

**核心功能**:
- ✅ **Circle 0-4 权限检查**: 基于用户圈层验证操作权限
- ✅ **RACI 矩阵验证**: 检查治理活动是否符合 Responsible/Accountable/Consulted/Informed 角色分配
- ✅ **层级边界保护**: 防止低权限用户修改高层级文件 (L0-L4)
- ✅ **违规检测与报告**: 生成详细的权限违规消息

### 解决什么问题

**问题 1**: Agent 如何知道自己是否有权限执行某个治理活动？  
**解决**: OPA 策略在任务执行前进行实时检查，返回 allow/deny 决策。

**问题 2**: 多个权限模型 (Circle + RACI + Layer) 如何协同工作？  
**解决**: 策略引擎自动融合三种模型，按优先级检查 (Circle → RACI → Layer)。

**问题 3**: 违规后如何追溯？  
**解决**: 所有决策记录 `violation` 消息，集成事件溯源系统 (M7-5)。

---

## §1 快速开始

### 1.1 安装 OPA CLI

```bash
# macOS (Homebrew)
brew install opa

# Linux
curl -L -o opa https://openpolicyagent.org/downloads/latest/opa_linux_amd64
chmod +x opa
sudo mv opa /usr/local/bin/

# 验证安装
opa version
```

### 1.2 运行测试

```bash
# 进入策略引擎目录
cd Infrastructure/Governance/policy_engine/

# 运行所有测试 (详细输出)
opa test . -v

# 生成覆盖率报告
opa test . --coverage --format=json | jq '.coverage'

# 快速检查 (使用 Makefile)
make test
make coverage
```

### 1.3 验证策略语法

```bash
# 检查语法错误
opa check permissions.rego

# 使用 Regal Linter (最佳实践检查)
regal lint .
```

### 1.4 交互式查询

```bash
# 启动 OPA REPL
opa run permissions.rego data/circles.yaml

# 查询示例
> data.governance.permissions.allow
> data.circles[0].name
> data.raci_matrix["rfc_approval"]["Prime"]
```

---

## §2 策略结构

### 2.1 文件组织

```
policy_engine/
├── permissions.rego          # 核心策略文件 (~200 lines)
├── permissions_test.rego     # 测试套件 (60+ 测试)
├── data/
│   └── circles.yaml          # Circle 0-4 + RACI 矩阵数据
├── README.md                 # 本文档
└── Makefile                  # 自动化命令
```

### 2.2 permissions.rego 各部分说明

| Section | 内容 | 作用 |
|---------|------|------|
| **§0 输入格式定义** | `input` 结构说明 | 标准化请求格式 |
| **§1 Circle 0-4 权限模型** | `circle_*_actions` 规则 | 基于圈层的权限检查 |
| **§2 RACI 矩阵权限检查** | `raci_matrix` 规则 | 基于角色的权限检查 |
| **§3 层级边界保护** | `layer_required_circle` 规则 | L0-L4 文件访问控制 |
| **§4 违规检测与消息生成** | `violation` 集合 | 生成详细错误消息 |
| **§5 辅助函数** | `get_user_circle` 等 | 代码复用 |
| **§6 策略元数据** | 版本、作者、标准 | 可追溯性 |

### 2.3 权限检查流程

```
1. 输入验证
   ↓
2. Circle 权限检查 (§1)
   ↓
3. RACI 矩阵检查 (§2) — 如果有 activity 字段
   ↓
4. 层级边界检查 (§3) — 如果有 layer 字段
   ↓
5. 汇总违规消息 (§4)
   ↓
6. 返回 allow (true/false) + violation (错误消息集合)
```

**优先级规则**:
- Circle 0 (God Mode) **跳过所有检查**
- RACI 矩阵 **优先于** Circle 权限 (治理活动)
- 层级边界 **独立检查** (文件访问控制)

---

## §3 使用示例

### 3.1 场景 1: Prime 批准 RFC

**输入**:
```json
{
  "user": {
    "name": "Prime",
    "circle": 0,
    "role": "Prime"
  },
  "action": "approve_rfc",
  "resource": {
    "type": "rfc",
    "id": "rfc_001",
    "layer": "L2"
  },
  "activity": "rfc_approval"
}
```

**查询**:
```bash
opa eval -d permissions.rego -d data/circles.yaml \
  -i input.json "data.governance.permissions.allow"
```

**输出**:
```json
{
  "result": [{"expressions": [{"value": true}]}]
}
```

**解释**: Circle 0 拥有 God Mode，所有操作自动通过。

---

### 3.2 场景 2: Worker 尝试批准 RFC (应拒绝)

**输入**:
```json
{
  "user": {
    "name": "Worker-Trae",
    "circle": 3,
    "role": "Worker"
  },
  "action": "approve_rfc",
  "resource": {
    "type": "rfc",
    "id": "rfc_002",
    "layer": "L2"
  },
  "activity": "rfc_approval"
}
```

**查询**:
```bash
opa eval -d permissions.rego -d data/circles.yaml \
  -i input.json "data.governance.permissions"
```

**输出**:
```json
{
  "result": [
    {
      "expressions": [
        {
          "value": {
            "allow": false,
            "violation": [
              "RACI_VIOLATION: Worker-Trae (role=Worker) cannot approve in activity=rfc_approval (RACI role not found or insufficient)"
            ]
          }
        }
      ]
    }
  ]
}
```

**解释**: Worker 不在 `rfc_approval` 的 RACI 矩阵中 (只有 Prime=A, Board=R, GM=C)，拒绝操作。

---

### 3.3 场景 3: Board 修改 L0 文件 (应拒绝)

**输入**:
```json
{
  "user": {
    "name": "BoardMember",
    "circle": 1,
    "role": "Board"
  },
  "action": "modify",
  "resource": {
    "type": "file",
    "id": "SOUL.md",
    "layer": "L0"
  },
  "activity": "architecture_approval"
}
```

**输出**:
```json
{
  "allow": false,
  "violation": [
    "LAYER_VIOLATION: BoardMember (Circle 1) cannot modify layer L0 (requires Circle 0)"
  ]
}
```

**解释**: L0 (天道层) 只能 Circle 0 修改，Board (Circle 1) 权限不足。

---

### 3.4 场景 4: GM 执行标准合规检查 (应通过)

**输入**:
```json
{
  "user": {
    "name": "GM",
    "circle": 2,
    "role": "GM"
  },
  "action": "execute",
  "resource": {
    "type": "compliance",
    "id": "check_001",
    "layer": "L3"
  },
  "activity": "standard_compliance"
}
```

**输出**:
```json
{
  "allow": true,
  "violation": []
}
```

**解释**: GM 在 `standard_compliance` 活动中是 Responsible (R)，可以执行检查。

---

## §4 测试指南

### 4.1 测试覆盖区域

**permissions_test.rego** 包含 60+ 测试用例，覆盖:

| 区域 | 测试数量 | 覆盖内容 |
|------|---------|---------|
| Circle 0-4 权限 | 20 | 每个圈层的权限边界 |
| RACI 矩阵 | 18 | 8 个治理活动的 R/A/C/I 角色 |
| 层级边界 | 12 | L0-L4 读写权限控制 |
| 违规消息 | 4 | PERMISSION_DENIED / RACI_VIOLATION / LAYER_VIOLATION |
| 辅助函数 | 3 | get_user_circle / is_god_mode / is_board_member |
| 边界条件 | 4 | 缺失字段、未知活动 |

**目标覆盖率**: > 80%

---

### 4.2 如何编写测试

**基础测试**:
```rego
test_circle_3_execution_execute_task if {
    result := permissions.allow with input as {
        "user": {"name": "Worker", "circle": 3, "role": "Worker"},
        "action": "execute_task",
        "resource": {"type": "task", "id": "task_789", "layer": "L4"},
        "activity": "rfc_approval"
    }
    result == true
}
```

**违规检测测试**:
```rego
test_circle_4_guest_cannot_execute_task if {
    result := permissions.allow with input as {
        "user": {"name": "Guest", "circle": 4, "role": "Guest"},
        "action": "execute_task",
        "resource": {"type": "task", "id": "task_999", "layer": "L4"},
        "activity": "rfc_approval"
    }
    result == false
    count(permissions.violation) > 0
}
```

**多重断言测试**:
```rego
test_layer_l1_circle_0_1 if {
    result_0 := permissions.allow with input as {...}
    result_0 == true

    result_1 := permissions.allow with input as {...}
    result_1 == true

    result_fail := permissions.allow with input as {...}
    result_fail == false
}
```

---

### 4.3 运行测试命令

```bash
# 运行所有测试 (详细输出)
opa test . -v

# 只运行特定测试
opa test . -v -r test_circle_0_god_mode

# 生成覆盖率报告 (JSON)
opa test . --coverage --format=json > coverage.json

# 查看覆盖率 (需要 jq)
opa test . --coverage --format=json | jq '.coverage'

# 失败时退出 (CI/CD 集成)
opa test . --fail-on-empty

# 使用 Makefile
make test        # 运行测试
make coverage    # 覆盖率报告
make lint        # Regal 代码检查
make check       # 完整检查 (lint + test + coverage)
```

---

## §5 集成指南

### 5.1 集成到 governance_check.py

**步骤 1**: 安装 OPA Python SDK
```bash
pip install opa-python-client
```

**步骤 2**: 启动 OPA Server
```bash
opa run --server \
  --bundle ./policy_engine/ \
  --addr :8181
```

**步骤 3**: 在 Python 中调用
```python
import requests

def check_permission(user, action, resource, activity):
    url = "http://localhost:8181/v1/data/governance/permissions"
    
    payload = {
        "input": {
            "user": user,
            "action": action,
            "resource": resource,
            "activity": activity
        }
    }
    
    response = requests.post(url, json=payload)
    result = response.json()["result"]
    
    return {
        "allow": result.get("allow", False),
        "violation": result.get("violation", [])
    }

# 使用示例
result = check_permission(
    user={"name": "Worker-Trae", "circle": 3, "role": "Worker"},
    action="approve_rfc",
    resource={"type": "rfc", "id": "rfc_001", "layer": "L2"},
    activity="rfc_approval"
)

if not result["allow"]:
    print(f"权限拒绝: {result['violation']}")
```

---

### 5.2 集成到 Agent 任务执行流程

**在任务执行前调用**:

```python
# Agent/Implementation/Lib/governance_check.py

def validate_governance_action(task):
    """在任务执行前验证治理权限"""
    user = {
        "name": task.agent_name,
        "circle": task.agent_circle,
        "role": task.agent_role
    }
    
    action = task.governance_action  # e.g., "approve_rfc"
    resource = {
        "type": task.resource_type,   # e.g., "rfc"
        "id": task.resource_id,       # e.g., "rfc_001"
        "layer": task.layer           # e.g., "L2"
    }
    activity = task.governance_activity  # e.g., "rfc_approval"
    
    result = check_permission(user, action, resource, activity)
    
    if not result["allow"]:
        raise GovernanceViolationError(
            f"权限拒绝: {result['violation']}"
        )
    
    return result
```

**在 PICKUP 阶段集成**:

```python
# Agent/Implementation/Lib/lifecycle.py

def pickup_task(task_id):
    task = load_task(task_id)
    
    # M7-4: 集成治理检查
    if task.has_governance_requirement:
        validate_governance_action(task)
    
    # 继续执行任务
    execute_task(task)
```

---

### 5.3 集成到事件溯源系统 (M7-5)

**记录所有决策到 W3C PROV**:

```python
# Infrastructure/Governance/event_sourcing.py

def record_governance_decision(decision):
    """记录治理决策到事件溯源系统"""
    prov_record = {
        "entity": decision["resource"],
        "activity": decision["activity"],
        "agent": decision["user"],
        "wasGeneratedBy": decision["action"],
        "atTime": datetime.utcnow().isoformat(),
        "allow": decision["allow"],
        "violation": decision["violation"]
    }
    
    # 写入事件存储
    append_to_event_log(prov_record)
    
    # 如果违规，触发告警
    if not decision["allow"]:
        trigger_governance_alert(prov_record)
```

---

## §6 故障排查

### 6.1 常见错误

**错误 1**: `opa: undefined ref: data.governance.permissions.allow`

**原因**: Package 名称不匹配文件路径。  
**解决**: 确保 `permissions.rego` 第一行是 `package governance.permissions`

---

**错误 2**: 测试运行但 `coverage` 为空

**原因**: 测试文件 package 名称错误。  
**解决**: 测试文件必须使用 `package governance.permissions_test` (加 `_test` 后缀)

---

**错误 3**: `violation` 集合为空但 `allow = false`

**原因**: 策略逻辑中缺少违规消息生成。  
**解决**: 检查 §4 违规检测与消息生成规则。

---

### 6.2 调试技巧

**打印中间变量**:
```rego
allow if {
    trace(sprintf("user_circle: %v", [input.user.circle]))
    trace(sprintf("action: %v", [input.action]))
    # ... 继续规则
}
```

**使用 OPA Playground**:
1. 访问 https://play.openpolicyagent.org
2. 粘贴 `permissions.rego` 和 `circles.yaml`
3. 输入测试 input
4. 实时查看决策结果

**启用详细日志**:
```bash
opa test . -v --explain=full
```

---

## §7 最佳实践

### 7.1 策略编写原则

1. **单一职责**: 每个规则只检查一种权限
2. **显式拒绝**: 优先写拒绝规则，最后写默认拒绝
3. **可测试性**: 每个规则至少 2 个测试 (通过 + 拒绝)
4. **文档化**: 关键规则添加 metadata annotation

### 7.2 性能优化

1. **避免嵌套循环**: 使用 `some...in` 代替多层 `[_]`
2. **提前退出**: God Mode 检查放在最前
3. **缓存数据**: 使用 `data.*` 而非重复计算
4. **限制集合大小**: `raci_matrix` 不超过 100 项

### 7.3 安全建议

1. **最小权限原则**: 默认拒绝，显式授权
2. **审计所有决策**: 集成事件溯源 (M7-5)
3. **定期审查**: 每季度审查 RACI 矩阵
4. **版本控制**: 所有策略变更需要 RFC 审批

---

## §8 参考资源

### 官方文档
- OPA 官方文档: https://openpolicyagent.org/docs
- Rego 语言参考: https://openpolicyagent.org/docs/policy-language
- 内置函数: https://openpolicyagent.org/docs/policy-reference

### 生产案例
- Gatekeeper (Kubernetes): https://github.com/open-policy-agent/gatekeeper
- Gatekeeper Library: https://github.com/open-policy-agent/gatekeeper-library

### 工具生态
- Regal Linter: https://github.com/StyraInc/regal
- OPA Playground: https://play.openpolicyagent.org

### SharedBrain 内部标准
- `Infrastructure/Governance/RACI_Matrix.md` — RACI 矩阵定义 (v1.0.0)
- `04-governance/02-standards/SoulInterface.md` — Circle 0-4 权限定义
- `04-governance/02-standards/GovernanceOps.md` — O-1~O-7 运营保障
- `Constitution/Charter.md` — Board 仲裁机制

---

## §9 变更历史

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|---------|
| 1.0.0 | 2026-02-14 | @Worker-OpenCode | 初始版本: Circle + RACI + Layer 混合模型 |

---

## §10 许可与维护

**维护者**: @Worker-OpenCode  
**审查周期**: 每季度  
**变更流程**: 需要 RFC 审批 (rfc_approval 活动)  
**紧急修复**: Circle 0 (Prime) 可直接修改  

**联系方式**:
- Inbox: INB-OpenCode-XXX
- Bulletin: MSG-YYYYMMDD-XXX
