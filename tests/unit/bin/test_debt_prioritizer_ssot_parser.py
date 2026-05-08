# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

import ast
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
