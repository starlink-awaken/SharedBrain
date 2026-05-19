---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs/operations
Summary: Operator runbook for fail-close decisions, rollback execution, and post-rollback verification for plugin, MCP, and federation ecosystem surfaces.
Tags:
  - ecosystem
  - rollback
  - fail-close
  - plugin
  - mcp
  - federation
  - operations
---

# Ecosystem Rollback Runbook

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责定义 plugin / MCP / federation 三条增长面的 fail-close 触发条件、rollback 执行动作与 post-rollback 验证。
它服务于 operator 与 on-call，提供可直接执行的 containment 与 fallback runbook。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `ecosystem-rollback-runbook.md` | rollback 主运行手册 | 需要执行 fail-close、停桥、降级或回退时 |
| `ecosystem-productization-profile.md` | 边界模型 | 需要先确认 surface 的默认路径与 fallback 语义时 |
| `ecosystem-governance-readiness.md` | readiness / approval gate | 需要确认 promotion 前的证据与 owner 条件时 |
| `../04-releases/_truth/ecosystem-fail-close-contract.json` | 机读 fail-close 契约 | 需要 CI / automation 消费 fail-close 规则时 |

## ✍️ 操作规范

- 本页只承载 rollback 与 containment 执行动作，不重复定义 onboarding 或 productization narrative。
- 任何 fail-close trigger、rollback target 或 verification command 变化时，先更新机读 truth，再同步本页。
- 所有生产关键回滚都必须附带 owner/on-call acknowledgment 与 incident record。

## 🔗 依赖关系

- 上级入口：`README.md`
- 边界模型：`ecosystem-productization-profile.md`
- readiness / approval：`ecosystem-governance-readiness.md`
- 机读真值：`../04-releases/_truth/ecosystem-fail-close-contract.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/ecosystem-rollback-runbook.md
python3 -m json.tool docs/04-releases/_truth/ecosystem-fail-close-contract.json
```

## 📚 文档位置

- 运营入口：`docs/03-operations/README.md`
- 边界模型：`docs/03-operations/ecosystem-productization-profile.md`
- readiness：`docs/03-operations/ecosystem-governance-readiness.md`
- 机读契约：`docs/04-releases/_truth/ecosystem-fail-close-contract.json`

## 🔄 如何更新本文件

- surface rollback 路径变化时同步更新对应章节、表格和验证命令。
- 新增 fail-close trigger 或 evidence 字段时同步更新本页和 truth artifact。
- 修改后运行本页列出的结构校验与 JSON 校验。

This runbook is the canonical operator reference for fail-close decisions, rollback execution, and post-rollback verification for the three ecosystem growth surfaces: plugin, MCP, and federation.

**Runtime core default path (never changes):**  
`CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`

Machine-readable fail-close contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`  
Governance readiness: `docs/03-operations/ecosystem-governance-readiness.md`

---

## When to fail closed

Fail-close any production-critical ecosystem route immediately when **any** of the following shared triggers applies:

| Trigger | Action |
|---|---|
| Owner or on-call is undefined | Stop the ecosystem route; route all traffic to core path |
| Readiness level is below allowed threshold | Block route promotion; hold at last passing tier |
| Rollback path is missing or unverified | Do not allow production-critical use; require rollback rehearsal first |
| Compatibility or integrity evidence is missing | Stop the route; require evidence before re-enabling |
| Sustained critical degradation is detected | Fail closed immediately; execute surface-specific rollback below |

> **Non-production-critical routes**: bounded degrade is allowed with explicit risk label, documented CLI/API fallback, and owner acknowledgment.

---

## Plugin rollback path

### Trigger to stop exposure

- Signature failure
- Scorecard failure
- Policy violation
- Error budget breach

### Immediate containment action

```bash
bos ext deactivate <plugin-id>
bos pulse --follow   # confirm route is no longer going to plugin
```

### Fallback route

Disable the plugin and return all traffic to the core task/call route:

```bash
# Core path verification
bos daemon status
bos task submit --payload '{"input": "test"}' --route core
```

### Verification command/check

```bash
bos ext info <plugin-id>    # confirm status = deactivated
bos pulse --follow          # confirm no error budget breach on core path
bos health                  # confirm system is healthy
```

### Owner/on-call acknowledgment requirement

- Incident/change record must be created before rollback begins.
- On-call owner must acknowledge containment action in the incident record.
- Post-rollback: restore known-good version only after owner sign-off.

### Fail-close / degrade table

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Production-critical plugin + any fail-close trigger | Fail-close | Deactivate plugin immediately | Core task/call route | Incident record + owner ack |
| Non-critical pilot plugin + degradation signal | Degrade allowed with explicit risk label | Add risk label; document CLI fallback | Core task/call route | Risk declaration + fallback doc |
| Rollback rehearsal missing for production-critical | Fail-close | Block promotion; require rehearsal | n/a | Rollback rehearsal record |

---

## MCP rollback path

### Trigger to stop exposure

- Health check failure
- Schema/compatibility mismatch
- High-risk request without approval
- Bridge instability

### Immediate containment action

```bash
bos mcp status     # confirm bridge state
bos mcp stop       # stop the MCP-dependent route
bos pulse --follow  # confirm traffic has shifted to core path
```

### Fallback route

Stop the MCP-dependent route and use CLI/API/core call path:

```bash
# Route via core call path
bos call bos://execution/<target>/<action> --payload '<json>'
```

### Verification command/check

```bash
bos mcp status              # confirm status = stopped
curl http://localhost:7421/health   # confirm bridge is unreachable or stopped
bos health                  # confirm core path is healthy
```

### Owner/on-call acknowledgment requirement

- On-call owner must acknowledge stop action before re-enabling the MCP bridge.
- Schema/compatibility fixes must be documented before restart.
- High-risk requests require explicit approval before re-enabling.

### Fail-close / degrade table

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Production-critical MCP route + health/schema/approval missing | Fail-close | Stop MCP bridge immediately | CLI/API/core call path | Incident record + health snapshot |
| Non-critical MCP integration + degradation | Degrade allowed with documented CLI/API fallback | Document fallback route; add risk label | CLI/API/core call path | Fallback declaration + owner ack |
| High-risk MCP request without approval | Fail-close | Reject request; stop route | CLI/API/core call path | Approval gap record |

---

## Federation rollback path

### Trigger to stop exposure

- Partition health breach
- Tier promotion evidence missing
- Cross-domain trust contract gap
- Rollback rehearsal missing for a promoted tier

### Immediate containment action

```bash
# Identify current tier and health
bos pulse --follow --metrics --slo
kubectl get pods -n sharedbrain   # check cross-node health
```

### Fallback route

Demote from the current tier to a lower-risk tier, ending at `single-node` if necessary:

```bash
# Demote to lower tier — follow deployment.md for tier rollback steps
kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain
kubectl rollout status deploy/sharedbrain-bos -n sharedbrain
bos daemon status
```

### Verification command/check

```bash
bos pulse --follow --metrics --slo   # confirm SLO baseline recovered
bos health                           # confirm single-node health
kubectl get pods -n sharedbrain      # confirm stable pod count for demoted tier
```

### Owner/on-call acknowledgment requirement

- Operator must open a demotion record before executing tier rollback.
- Partition health must be confirmed stable before closing the incident.
- If rollback from `trusted-cluster` -> `single-node`, notify all federated-domain owners.

### Fail-close / degrade table

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Partition health breach | Fail-close to lower tier | Demote tier; confirm SLO recovery | Lower tier, ending at single-node | Health snapshot + partition log |
| Tier promotion evidence missing | Fail-close (block promotion) | Do not promote; require evidence | Hold at current lower tier | Evidence gap record |
| Cross-domain trust contract gap | Fail-close on affected domain | Isolate affected domain; demote | Lower tier or single-node | Trust contract audit |
| Rollback rehearsal missing for promoted tier | Fail-close (block) | Require rehearsal before production-critical use | n/a | Rehearsal record |

---

## Post-rollback verification

After any rollback, confirm the following before closing the incident:

1. The ecosystem route is fully stopped or demoted (check status commands above).
2. The core path or lower-tier fallback is responding correctly:
   ```bash
   bos pulse --follow
   bos daemon status
   bos health
   ```
3. SLO baselines are recovered (see `docs/40-operations/43-slo-baseline.md`).
4. No residual traffic is flowing through the failed surface.
5. The incident/change record has all required artifacts attached.

---

## Evidence to capture

Each rollback record must include:

| Evidence | Source |
|---|---|
| Fail-close trigger(s) observed | Monitoring logs / pulse output |
| Containment action taken with timestamp | Command transcript |
| Fallback route confirmation | `bos pulse --follow` output |
| SLO recovery validation | `bos pulse --follow --metrics --slo` |
| Owner/on-call acknowledgment | Incident record |
| Root cause summary | Post-incident note |
| Follow-up actions with owners and deadlines | Incident record |

Machine-readable fail-close contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`
