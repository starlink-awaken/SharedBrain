from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Debt Prioritizer Ssot Parser ≡ Test
# 内涵 ≝ {Test, Debt, Prioritizer, Ssot, Parser}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDebtPrioritizerSsotParser)}
# 功能 ⊢ {Test_Debt, Debt_Prioritizer, Prioritizer_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import ast
import json
from pathlib import Path

from bin.devtools.governance.debt_prioritizer import (
    DEFAULT_DEBT_REGISTER,
    DebtPrioritizer,
)


def test_debt_prioritizer_default_register_points_to_ssot_tracker() -> None:
    assert DEFAULT_DEBT_REGISTER == "docs/25-implementation/milestones/tech-debt-tracker.md"


def test_governance_cli_default_register_points_to_ssot_tracker() -> None:
    governance_path = Path("bin/devtools/governance/governance.py")
    tree = ast.parse(governance_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "DEFAULT_DEBT_REGISTER":
                    assert isinstance(node.value, ast.Constant)
                    assert node.value.value == DEFAULT_DEBT_REGISTER
                    return
    raise AssertionError("DEFAULT_DEBT_REGISTER assignment not found in governance.py")


def test_debt_prioritizer_parses_ssot_active_table(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-002 | 类型注解不完整 | Ruff 静态分析 | P2 | 可维护性 | IN_PROGRESS |",
                "| TD-023 | 包拓扑阻塞静态分析 | 深度扫描 | P1 | 静态分析可靠性 | PARTIAL — still ongoing |",
                "| TD-025 | 导入结构缺失 | 修复 | P0 | 稳定性 | ✅ RESOLVED |",
                "",
                "## 其他章节",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 3
    assert '"id": "TD-002"' in report
    assert '"status": "in_progress"' in report
    assert '"id": "TD-023"' in report
    assert '"status": "partial"' in report
    assert '"id": "TD-025"' in report
    assert '"status": "resolved"' in report


def test_debt_prioritizer_fails_closed_on_unknown_ssot_status(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-100 | 示例债务 | 深度扫描 | P1 | 稳定性 | IN_REVIEW |",
                "",
                "## 其他章节",
                "### TD-999: legacy fallback should not load",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 0
    assert '"total_debts": 0' in report
    assert "TD-999" not in report


def test_debt_prioritizer_fails_closed_on_duplicate_ssot_debt_ids(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-100 | 示例债务A | 深度扫描 | P1 | 稳定性 | IN_PROGRESS |",
                "| TD-100 | 示例债务B | 深度扫描 | P1 | 稳定性 | PARTIAL |",
                "",
                "## 其他章节",
                "### TD-999: legacy fallback should not load",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 0
    assert '"total_debts": 0' in report
    assert "TD-999" not in report


def test_debt_prioritizer_fails_closed_on_malformed_ssot_active_row(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-100 | 示例债务 | 深度扫描 | P1 | 稳定性 | IN_PROGRESS",
                "",
                "## 其他章节",
                "### TD-999: legacy fallback should not load",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 0
    assert '"total_debts": 0' in report
    assert "TD-999" not in report


def test_debt_prioritizer_fails_closed_on_unresolved_status_token(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-100 | 示例债务 | 深度扫描 | P1 | 稳定性 | UNRESOLVED |",
                "",
                "## 其他章节",
                "### TD-999: legacy fallback should not load",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 0
    assert '"total_debts": 0' in report
    assert "TD-999" not in report


def test_debt_prioritizer_fails_closed_on_ssot_header_drift(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 状态 | 影响面 |",
                "|----|------|--------|------|------|--------|",
                "| TD-100 | 示例债务 | 深度扫描 | P1 | IN_PROGRESS | 稳定性 |",
                "",
                "## 其他章节",
                "### TD-999: legacy fallback should not load",
            ]
        ),
        encoding="utf-8",
    )

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(str(register))
    report = prioritizer.generate_report("json")

    assert count == 0
    assert '"total_debts": 0' in report
    assert "TD-999" not in report


def test_debt_prioritizer_writes_debt_zero_audit_artifacts(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-002 | 类型注解不完整 | Ruff 静态分析 | P2 | 可维护性 | IN_PROGRESS |",
                "| TD-023 | 包拓扑阻塞静态分析 | 深度扫描 | P1 | 静态分析可靠性 | PARTIAL |",
                "| TD-025 | 导入结构缺失 | 修复 | P0 | 稳定性 | ✅ RESOLVED |",
            ]
        ),
        encoding="utf-8",
    )
    artifact_dir = tmp_path / "wave8_evidence"

    prioritizer = DebtPrioritizer()
    assert prioritizer.load_from_markdown(str(register)) == 3
    outputs = prioritizer.write_debt_zero_audit_artifacts(
        register_path=str(register),
        artifact_dir=str(artifact_dir),
        wave="wave-8",
        lane="lane-f",
    )

    for key in ("report", "audit", "residuals", "manifest", "validation_manifest"):
        assert Path(outputs[key]).exists()

    report = json.loads(Path(outputs["report"]).read_text(encoding="utf-8"))
    audit = json.loads(Path(outputs["audit"]).read_text(encoding="utf-8"))
    residuals = json.loads(Path(outputs["residuals"]).read_text(encoding="utf-8"))
    manifest = json.loads(Path(outputs["manifest"]).read_text(encoding="utf-8"))
    validation_manifest = json.loads(Path(outputs["validation_manifest"]).read_text(encoding="utf-8"))

    assert report["summary"]["total_debts"] == 3
    assert audit["summary"]["total_active"] == 3
    assert audit["summary"]["residual_count"] == 2
    assert [row["id"] for row in audit["debts"]] == ["TD-002", "TD-023", "TD-025"]
    assert [row["residual"] for row in audit["debts"]] == [True, True, False]

    assert residuals["residual_count"] == 2
    assert [row["id"] for row in residuals["residuals"]] == ["TD-002", "TD-023"]

    artifact_paths = [entry["path"] for entry in manifest["artifacts"]]
    assert outputs["report"] in artifact_paths
    assert outputs["audit"] in artifact_paths
    assert outputs["residuals"] in artifact_paths
    assert validation_manifest["status"] == "pass"
    assert validation_manifest["manifest"]["path"] == outputs["manifest"]


def test_debt_prioritizer_writes_residual_baseline_vs_current_diff(tmp_path: Path) -> None:
    register = tmp_path / "tracker.md"
    register.write_text(
        "\n".join(
            [
                "## 活跃债务 (Active)",
                "| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |",
                "|----|------|--------|------|--------|------|",
                "| TD-002 | 类型注解不完整 | Ruff 静态分析 | P2 | 可维护性 | IN_PROGRESS |",
                "| TD-023 | 包拓扑阻塞静态分析 | 深度扫描 | P1 | 静态分析可靠性 | PARTIAL |",
                "| TD-025 | 导入结构缺失 | 修复 | P0 | 稳定性 | ✅ RESOLVED |",
            ]
        ),
        encoding="utf-8",
    )
    baseline = tmp_path / "baseline.json"
    baseline.write_text(
        json.dumps(
            {
                "residuals": [
                    {
                        "id": "TD-002",
                        "title": "类型注解不完整",
                        "priority": "P2",
                        "status": "open",
                        "residual_reason": "open",
                    },
                    {
                        "id": "TD-024",
                        "title": "测试收集环境不纯",
                        "priority": "P1",
                        "status": "partial",
                        "residual_reason": "partial",
                    },
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    artifact_dir = tmp_path / "wave10_evidence"

    prioritizer = DebtPrioritizer()
    assert prioritizer.load_from_markdown(str(register)) == 3
    outputs = prioritizer.write_debt_zero_audit_artifacts(
        register_path=str(register),
        artifact_dir=str(artifact_dir),
        wave="wave-10",
        lane="lane-e",
        residual_baseline_path=str(baseline),
    )

    diff_path = Path(outputs["residual_baseline_vs_current"])
    assert diff_path.exists()
    diff_payload = json.loads(diff_path.read_text(encoding="utf-8"))

    assert diff_payload["summary"]["resolved_since_baseline_count"] == 1
    assert diff_payload["summary"]["new_since_baseline_count"] == 1
    assert diff_payload["summary"]["changed_since_baseline_count"] == 1
    assert diff_payload["summary"]["unchanged_since_baseline_count"] == 0
    audit_payload = json.loads(Path(outputs["audit"]).read_text(encoding="utf-8"))
    assert audit_payload["residual_baseline_diff"]["path"] == outputs["residual_baseline_vs_current"]
    assert audit_payload["residual_baseline_diff"]["summary"] == diff_payload["summary"]

    validation_manifest = json.loads(Path(outputs["validation_manifest"]).read_text(encoding="utf-8"))
    assert validation_manifest["status"] == "pass"
    assert validation_manifest["residual_baseline_diff_summary"] == diff_payload["summary"]

    assert [row["id"] for row in diff_payload["resolved_since_baseline"]] == ["TD-024"]
    assert [row["id"] for row in diff_payload["new_since_baseline"]] == ["TD-023"]
    assert [row["id"] for row in diff_payload["changed_since_baseline"]] == ["TD-002"]
