---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Updated: "2026-04-28"
Authority: AGENTS.md
Layer: L-1
Summary: How to contribute code, tests, docs, and architecture-safe changes to SharedBrain B-OS.
---

# Contributing to SharedBrain B-OS

Thanks for helping improve SharedBrain B-OS.

This project is an AI agent orchestration platform with a strict layered architecture. Contributions are welcome across runtime code, tests, docs, demos, and operational tooling, but every change must preserve the repository's architectural rules and verification standards.

## Quick start

```bash
git clone <repo-url> SharedBrain
cd SharedBrain

python3.13 -m venv .venv
source .venv/bin/activate

pip install -r requirements/core.txt
pip install -r requirements/dev.txt
```

## Daily verification commands

Run these before opening or updating a pull request:

```bash
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

You can also use the project devtool entrypoint:

```bash
bin/bos-dev lint
bin/bos-dev test
bin/bos-dev check
bin/bos-dev health
```

### Make 命令 (推荐)

```bash
make help           # 查看所有可用命令
make install-dev    # 安装开发依赖 + pre-commit hooks
make test           # 运行单元测试
make lint           # 运行 ruff linter
make type-check     # 运行 mypy 类型检查
make format         # 格式化代码
make check          # 运行所有检查 (lint + type-check + audit)
make test-coverage  # 覆盖率报告
make audit          # 元数据审计
make docs           # 本地文档预览
```

## Contribution workflow

1. Start from a clear problem statement or issue.
2. Follow TDD: write a failing test first, then implement the smallest safe fix.
3. Keep changes surgical and architecture-safe.
4. Re-run the relevant validation commands.
5. Update user-facing docs when behavior changes.
6. Open a PR with a concise summary, evidence, rollout notes, and architecture impact classification.

## Architecture rules that contributors must keep

- Respect the dependency arrow: `organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore`
- Do not remove architecture symlinks such as `D_*` or `Z_*`
- Do not add new product path hacks like `sys.path.insert(...)`
- New Python files must include YAML frontmatter
- Cross-domain runtime calls should prefer `bos://` dispatch over direct coupling

## Required architecture impact summary

If your PR touches runtime behavior, contracts, operator surfaces, or architecture/governance docs, include this summary in the PR body:

- impacted layer(s): `Surface / Coordination / Lifeform / Domain / Kernel / Constitution`
- impacted HIVE-CONTINUUM seam(s): `Multimodal / Continuity / Federation / Legacy / N/A`
- canonical contract / truth object touched
- blast radius: `local / device / node / family / cluster`
- a short note on why `surface != truth` still holds

## Pull request checklist

- Tests added or updated for the behavior change
- `ruff check . 2>&1 | grep -v E902` passes
- `python3 bin/metadata_audit.py --strict` stays green
- README, CLI docs, or operator docs updated if needed
- PR description identifies impacted layer(s) and HIVE-CONTINUUM seam(s)
- PR description names the canonical contract / truth object and blast radius
- No unrelated refactors bundled into the PR

## Maintainer and OSS readiness references

When you are preparing changes for external adopters, releases, or support handoff, use these docs together:

- `docs/60-api/60-bos-capabilities-catalog.md` — public capability surfaces and integration entry points
- `docs/40-operations/README.md` — operator recovery steps and on-call runbook
- `docs/25-implementation/milestones/p10-release-cadence.md` — release cadence, gate criteria, and CHANGELOG rules
- `CHANGELOG.md` — end-user visible release notes

## End-to-end and demo verification

After verifying unit tests, run the integration and demo suites:

```bash
python3 -m pytest tests/integration/ -v --timeout=120   # E2E and CLI journey tests
python3 docs/archive/legacy_20260428/demos/run_all_demos.py                           # unified demo runner
```

## Where to go next

- `README.md` for the product overview and quick start
- `AGENTS.md` for repository rules and validation commands
- `docs/archive/root_cleanup_20260428/SOUL.md` for system constitution and non-negotiable constraints
- `docs/20-architecture/` for deep architecture context
- `docs/30-user-guides/README.md` for CLI behavior and user workflows
