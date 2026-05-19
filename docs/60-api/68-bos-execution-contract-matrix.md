---
Type: LeafNavigator
Status: FROZEN
Version: 1.0.0
Frozen-Date: 2026-03-31
Updated: '2026-05-17'
Layer: L3
Domain: docs/api
Summary: Wave 1 BOS execution/control-plane contract matrix for the runtime truth path.
Authority: docs/AGENTS.md
Tags:
- api
- bos-uri
- execution
- control-plane
- frozen
---

# BOS execution contract matrix

Wave 1 freezes the BOS URI execution/control-plane contract in one shared runtime source:
`nucleus/Z-Microkernel/infrastructure/bos_daemon/execution_contract.py`.

## 🗺️ 位置与职责

本页位于 `docs/60-api/`，作为 Wave 1 execution/control-plane contract 的冻结矩阵入口。
它服务于 operator / integrator 对 `_control_plane`、fallback、CLI/daemon handoff 的核对，
不替代运行时实现本身。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `68-bos-execution-contract-matrix.md` | Wave 1 execution contract matrix | 需要核对 `_control_plane` / fallback 冻结真相时 |
| `bos-uri-v1-reference.md` | BOS-URI v1 冻结参考 | 需要查看 BOS-URI 调用方式、审批、错误处理时 |
| `../01-users/03-guides/cli-guide.md` | CLI guide | 需要从 operator journey 理解命令入口时 |

## ✍️ 操作规范

- 本页保持 `FROZEN` 语义：只同步 Wave 1 execution/control-plane 契约，不扩展到未冻结的实验路径。
- `_control_plane` 模式、fallback allowlist、operator journey 必须与运行时实现一致。
- 若运行时真相发生变化，应优先更新 `execution_contract.py` 和相关测试，再同步本页。

## 🔗 依赖关系

- 运行时真相：`nucleus/Z-Microkernel/infrastructure/bos_daemon/execution_contract.py`
- CLI contract：`bin/bos_cli/api_client.py`
- Daemon gate：`nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py`
- Daemon fallback allowlist：`nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py`
- 相关参考：`bos-uri-v1-reference.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/60-api/68-bos-execution-contract-matrix.md
python3 -m pytest tests/unit/test_api_docs_quality.py \
  tests/unit/test_backlog_doc_truth_refresh.py \
  tests/unit/nucleus/Z-Microkernel/infrastructure/bos_daemon/test_execution_contract.py \
  -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- API 导航：`docs/60-api/README.md`
- BOS-URI 参考：`bos-uri-v1-reference.md`
- CLI guide：`../01-users/03-guides/cli-guide.md`

## 🔄 如何更新本文件

- 仅在 Wave 1 execution/control-plane 冻结真相需要同步时更新本页。
- 修改后重新运行本页列出的 `context_compiler` 和 focused pytest。

## Frozen control-plane matrix

| BOS URI slice | Daemon required | Frozen control-plane mode | `_control_plane` expectation | Fallback allowed |
|---|---:|---|---|---:|
| `bos://execution/*` | yes | `session_auto_attach_and_gate` | Active session auto-attaches in CLI and daemon gate evaluates it | no |
| `bos://execution/swarm/governance_action` | yes | `session_auto_attach_and_gate` | Active session auto-attaches in CLI and daemon gate evaluates it | yes |
| other `bos://*` URIs | yes | `passthrough_only` | CLI only forwards an explicit `_control_plane`; daemon gate does not consume it | no |

## Operator notes

- CLI contract lives in `bin/bos_cli/api_client.py`.
- Daemon fallback allowlist lives in `nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py`.
- Daemon gate posture lives in `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py`.
- `bos execution synthesize` is intentionally out-of-band for this matrix because it runs locally and does not dispatch a BOS URI through the daemon.

## Canonical operator journey

```bash
bos task submit --intent "Summarise the current repository status" --yes
bos task status <task_id>
bos results show <task_id>
bos pulse --follow

# Only when approval is required:
bos approval pending --limit 10
bos approval show <proposal_id>
bos approval submit <proposal_id> --approver you --reason "looks good"
```
