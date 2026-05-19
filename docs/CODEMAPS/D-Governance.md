---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# D-Governance Code Map

> Roles, policies, and system governance

## Overview

D-Governance manages:
- Role definitions and assignments
- Policy enforcement
- Approval workflows
- XAI (Explainable AI) framework
- Ethical AI governance
- Federated learning coordination

**Location:** `organs/D_Governance/`  
**Layer:** L2  
**Domain:** Governance

## Directory Structure

```
organs/D_Governance/
├── README.md
├── AGENTS.md
├── organs/
│   ├── __init__.py
│   ├── role_manager.py           # Role management
│   ├── policy_engine.py          # Policy enforcement
│   ├── approval_queue.py         # Approval workflows
│   ├── xai_framework.py          # Explainable AI
│   ├── ethical_governance.py     # Ethical AI
│   ├── federated_learning.py     # FL coordination
│   └── governance_api.py         # API endpoints
├── tests/
│   ├── __init__.py
│   ├── test_role_manager.py
│   ├── test_policy_engine.py
│   └── test_approval_queue.py
└── config/
    ├── roles/
    │   ├── @Prime.yaml
│   ├── @Builder.yaml
│   └── @SRE.yaml
    └── governance.yaml
```

## Key Classes

### RoleManager

Manages roles and permissions.

**File:** `organs/role_manager.py`

```python
class RoleManager(BaseMembrane):
    async def assign_role(self, agent_id: str, role: str) -> bool
    async def get_role(self, agent_id: str) -> Role
    async def check_permission(self, agent_id: str, action: str) -> bool
    async def list_roles(self) -> List[Role]
```

### PolicyEngine

Enforces system policies.

**File:** `organs/policy_engine.py`

```python
class PolicyEngine(BaseMembrane):
    async def evaluate(self, action: Action, context: Context) -> Decision
    async def add_policy(self, policy: Policy) -> PolicyId
    async def remove_policy(self, policy_id: PolicyId) -> bool
    async def get_active_policies(self) -> List[Policy]
```

### ApprovalQueue

Manages approval workflows.

**File:** `organs/approval_queue.py`

```python
class ApprovalQueue(BaseMembrane):
    async def submit_for_approval(self, request: Request) -> RequestId
    async def approve(self, request_id: RequestId, approver: str) -> bool
    async def reject(self, request_id: RequestId, reason: str) -> bool
    async def get_pending(self) -> List[Request]
```

### XAIFramework

Provides explainability for AI decisions.

**File:** `organs/xai_framework.py`

```python
class XAIFramework(BaseMembrane):
    async def explain_decision(self, decision_id: str) -> Explanation
    async def trace_execution(self, task_id: str) -> ExecutionTrace
    async def generate_report(self, filters: dict) -> XAIReport
```

## Built-in Roles

| Role | Authority | Description |
|------|-----------|-------------|
| @Prime | Highest | System owner, final authority |
| @Builder | High | Development and architecture |
| @SRE | Medium | Operations and deployment |
| @Researcher | Low | Analysis and research |
| @Auditor | Read-only | Read-only audit access |

## BOS-URI Endpoints

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Governance/role/assign` | POST | Assign role |
| `bos://D-Governance/policy/check` | POST | Check policy |
| `bos://D-Governance/approval/submit` | POST | Submit for approval |
| `bos://D-Governance/approval/list` | GET | List pending approvals |
| `bos://D-Governance/xai/explain` | GET | Get explanation |

## Policy Types

```yaml
policy_types:
  - name: access_control
    description: Who can access what
    
  - name: rate_limiting
    description: API rate limits
    
  - name: resource_quota
    description: Resource usage limits
    
  - name: approval_required
    description: Actions requiring approval
```

## Dependencies

### Upstream (Uses)
- `bos://D-Immunity/audit/*` - Audit logs
- `bos://D-Memory/store` - Policy storage
- `nucleus.Z_Microkernel.facades.identity_facade`

### Downstream (Used By)
- All organs - Policy enforcement
- `bos://D-Execution/task/submit` - Task approval
- `bos://D-Gateway/api/*` - API access control

## Configuration

**File:** `config/governance.yaml`

```yaml
governance:
  roles:
    default_role: @Researcher
    auto_assign: false
    
  policies:
    enforcement: strict
    cache_ttl: 300
    
  approval:
    auto_approve_low_risk: false
    timeout: 86400  # 24 hours
    
  xai:
    enabled: true
    tracing_level: detailed
    retention_days: 30
```

## Testing

```bash
# Run governance tests
python3 -m pytest organs/D_Governance/tests/ -v

# Test role assignment
python3 -m pytest organs/D_Governance/tests/test_role_manager.py -v

# Test policy engine
python3 -m pytest organs/D_Governance/tests/test_policy_engine.py -v
```

## Usage Examples

### Check Permission

```python
# Check if agent can perform action
has_permission = await governance.call_uri(
    "bos://D-Governance/policy/check",
    {"agent_id": "@Builder", "action": "deploy.production"}
)
```

### Submit for Approval

```python
# Submit high-risk action for approval
request_id = await governance.call_uri(
    "bos://D-Governance/approval/submit",
    {
        "action": "delete.database",
        "requester": "@Builder",
        "justification": "Cleanup old data"
    }
)
```

### Get XAI Explanation

```python
# Explain an AI decision
explanation = await governance.call_uri(
    "bos://D-Governance/xai/explain",
    {"decision_id": "dec-12345"}
)
print(explanation.reasoning)
```

## API Documentation

- [Reputaion System](../02-developers/03-api/reputation-system.md)
- [Smart Assistant API](../02-developers/03-api/smart-assistant-api.md)

## Related Architecture

- S5 Human Oversight - Human authority principle
- [Ethical AI](../20-architecture/README.md) - Ethics framework

---

*Last updated: 2026-03-29*
