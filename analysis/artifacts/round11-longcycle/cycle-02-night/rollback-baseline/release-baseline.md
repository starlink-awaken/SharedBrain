---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Release Baseline Report

- Version: `10.0.0`
- Timestamp: `2026-04-25T16:14:16.400493+00:00`
- Overall Status: `warning`

## 检查结果

| 检查项 | 状态 | 说明 |
|---|---|---|
| version-file | pass | Found: /Volumes/Workspace/SharedBrain/version.json |
| core-ci-workflow | pass | Found: /Volumes/Workspace/SharedBrain/.github/workflows/ci.yml |
| release-workflow | pass | Found: /Volumes/Workspace/SharedBrain/.github/workflows/release.yml |
| tests-directory | pass | Found: /Volumes/Workspace/SharedBrain/tests |
| git-worktree-clean | warn | Working tree has uncommitted changes |

## 风险

- [MEDIUM] git-worktree-clean: Working tree has uncommitted changes

## 回滚建议

- Rollback to previous stable tag before v10.0.0 if runtime checks fail.
- Disable release-baseline workflow and rerun core CI for emergency stabilization.
- Restore last known-good release metadata from version.json in main branch.
