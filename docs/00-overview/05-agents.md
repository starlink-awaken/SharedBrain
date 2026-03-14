---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Summary: Overview guide for AI coding agents, with canonical pointers to AGENTS.md and SOUL.md.
---

## 0. 形式化摘要 ≝

```logic
Document(AgentGuide) :
    Define(Goal)    : 帮助 AI coding agents 快速识别仓库约束、测试命令与权威文档
    Define(Scope)   : 入口导航、代码约束、验证命令与代理工作边界
□ (Agent_Ready ↔ Agent_reads_canonical_guides_before_editing_runtime_code)
Constraint: "[!!] Root AGENTS.md and SOUL.md remain the canonical agent contracts"
```

## 🤖 AI Semantic Context

> **AI 指引**: 将本页视为 overview 层摘要；真正执行前仍必须读取 root `AGENTS.md` 与相关子目录 `AGENTS.md`。
>
> **使用时机**:
> 1. AI agent 需要快速理解仓库边界时
> 2. 开始修改前寻找 canonical guide 时
>
> **禁止行为**:
> - 不要只依赖本页就开始改运行时代码



# AGENTS.md — SharedBrain B-OS Agent Architecture

> Authoritative reference for AI coding agents, contributors, and automated tooling
> operating on this codebase.
## 2. Code Conventions

- **Python ≥ 3.13** — use native `X | Y` unions, `match`, and current project runtime assumptions.
- **Ruff** for lint and import hygiene (`pyproject.toml` config).
  Run: `ruff check . 2>&1 | grep -v E902`
- **Pytest** for verification.
  Run: `python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
- All public modules carry a YAML frontmatter docstring (Type/Status/Layer/Summary).
- `_log = logging.getLogger(__name__)` — standard logger name.
## 4. Running the Test Suite

```bash
# Integration tests (must show 18 passed)
python3 -m pytest tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py -q --timeout=30

# Broader unit tests
python3 -m pytest tests/unit/nucleus/ tests/unit/organs/ -q --timeout=60 \
  --continue-on-collection-errors \
  --ignore=tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py \
  --ignore=tests/unit/organs/D-Memory/nks
```

---

## 5. Making Changes

1. Interfaces in `nucleus/interfaces/` are **frozen contracts** — do not
   remove or rename public symbols without a migration.
2. Every new `ISynapseWorker` implementation must pass the three-method
   contract (`describe`, `accept`, `heartbeat`).
3. Run `ruff check . 2>&1 | grep -v E902` before committing.
4. Commit message format: `type(scope): summary\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`
