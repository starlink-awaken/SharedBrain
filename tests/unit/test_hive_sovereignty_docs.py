from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHECKLIST_PATH = (
    PROJECT_ROOT
    / "docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md"
)
RUNBOOK_PATH = PROJECT_ROOT / "docs/40-operations/hive-sovereignty-runbook.md"
REVIEW_TEMPLATE_PATH = (
    PROJECT_ROOT
    / "docs/25-implementation/active/20260325-hive-sovereignty-program/quarterly-review-template.md"
)
COCKPIT_DEMO_GUIDE_PATH = (
    PROJECT_ROOT / "docs/30-user-guides/36-governance-cockpit-demo.md"
)
COCKPIT_DEMO_SHOWCASE_PATH = (
    PROJECT_ROOT / "docs/30-user-guides/37-governance-cockpit-demo-showcase.html"
)
USER_GUIDES_INDEX_PATH = PROJECT_ROOT / "docs/30-user-guides/README.md"
USER_GUIDES_AGENTS_PATH = PROJECT_ROOT / "docs/30-user-guides/AGENTS.md"
DEMOS_README_PATH = PROJECT_ROOT / "demos/README.md"
DEMOS_RUN_ALL_PATH = PROJECT_ROOT / "demos/RUN_ALL.sh"
DEMO_PACKAGE_PATH = PROJECT_ROOT / "demos/tools/DEMO_PACKAGE.md"
DEMOS_AGENTS_PATH = PROJECT_ROOT / "demos/AGENTS.md"


def test_release_readiness_checklist_covers_all_five_gates() -> None:
    content = CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "Blueprint Gate" in content
    assert "Architecture Review Gate" in content
    assert "Implementation Readiness Gate" in content
    assert "Verification Gate" in content
    assert "Operational Readiness Gate" in content
    assert "docs/30-user-guides/36-governance-cockpit-demo.md" in content
    assert "demos/README.md" in content
    assert "python demos/tools/run_all_demos.py --list" in content
    assert "python demos/tools/run_all_demos.py --only governance-cockpit" in content


def test_hive_sovereignty_runbook_covers_cockpit_onboarding_and_lineage() -> None:
    content = RUNBOOK_PATH.read_text(encoding="utf-8")

    assert "驾驶舱模式异常处置" in content
    assert "cockpit 视图选型" in content
    assert "bos governance cockpit --task-id <task-id>" in content
    assert "bos governance cockpit --task-id <task-id> --compact" in content
    assert "bos governance cockpit --task-id <task-id> --card" in content
    assert "bos governance cockpit --task-id <task-id> --card --copy-command" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html --output /tmp/cockpit.html" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo --bundle-tasks task-a,task-b" in content
    assert "manifest.json" in content
    assert "total_tasks / critical / attention / contained / stable" in content
    assert "index_page / primary_page / generated_at" in content
    assert "pages.index / pages.primary / pages.tasks" in content
    assert "site.title / site.kind / site.generated_at / site.primary_task_id" in content
    assert "bos governance cockpit --task-id <task-id> --json --compact" in content
    assert "Onboarding / Orchestration 载荷异常" in content
    assert "orchestration_metadata" in content
    assert "谱系 / 治理异常" in content
    assert "bos governance apply-action" in content
    assert "FROZEN / RECLAIMED" in content
    assert "dispatch_to_swarm()" in content
    assert "回滚与降级" in content


def test_operating_model_mentions_governance_action_feedback_loop() -> None:
    content = (
        PROJECT_ROOT
        / "docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md"
    ).read_text(encoding="utf-8")

    assert "freeze / downgrade / reclaim / restore" in content
    assert "audit-results" in content


def test_governance_cockpit_demo_guide_covers_snapshot_and_bundle_workflows() -> None:
    content = COCKPIT_DEMO_GUIDE_PATH.read_text(encoding="utf-8")

    assert "bos governance cockpit --task-id <task-id> --snapshot" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html --output /tmp/cockpit.html" in content
    assert "bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo" in content
    assert "--bundle-tasks task-a,task-b" in content
    assert "manifest.json" in content
    assert "total_tasks" in content
    assert "critical" in content
    assert "index_page" in content
    assert "primary_page" in content
    assert "generated_at" in content
    assert "pages.index" in content
    assert "pages.primary" in content
    assert "pages.tasks" in content
    assert "site.title" in content
    assert "site.kind" in content
    assert "site.generated_at" in content
    assert "Total Tasks / Critical / Attention / Stable" in content
    assert "Last Updated / Generated At" in content
    assert "python demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo" in content
    assert "python demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo" in content
    assert "python demos/tools/governance_cockpit_demo_runner.py --task-id task-a /tmp/cockpit-demo" in content
    assert "local_possession" in content
    assert "local_command" in content
    assert "/tmp/cockpit-demo/consumer-artifacts/consumer-summary.html" in content
    assert "/tmp/cockpit-demo/consumer-artifacts/consumer-summary.json" in content


def test_governance_cockpit_demo_showcase_is_linked_and_self_describing() -> None:
    content = COCKPIT_DEMO_SHOWCASE_PATH.read_text(encoding="utf-8")

    assert "Governance Cockpit Demo Showcase" in content
    assert "bos governance cockpit --task-id task-cockpit-bundle-a --snapshot --html --output /tmp/cockpit.html" in content
    assert "bos governance cockpit --task-id task-cockpit-bundle-a --snapshot --html --bundle-dir /tmp/cockpit-demo --bundle-tasks task-cockpit-bundle-b" in content
    assert "./36-governance-cockpit-demo.md" in content


def test_user_guides_index_links_governance_cockpit_demo_guide() -> None:
    content = USER_GUIDES_INDEX_PATH.read_text(encoding="utf-8")

    assert "36-governance-cockpit-demo.md" in content
    assert "Governance Cockpit Demo" in content
    assert "37-governance-cockpit-demo-showcase.html" in content
    assert "静态样板页" in content
    assert "Governance Cockpit 正式入口" in content
    assert "python demos/tools/run_all_demos.py --only governance-cockpit" in content


def test_demos_readme_includes_copy_paste_governance_cockpit_flow() -> None:
    content = DEMOS_README_PATH.read_text(encoding="utf-8")

    assert "Governance Cockpit Copy-Paste Flow" in content
    assert "bos governance cockpit \\" in content
    assert "python demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo" in content
    assert "python demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo" in content
    assert "local_possession / local_command" in content
    assert "/tmp/cockpit-demo/consumer-artifacts/consumer-summary.html" in content


def test_demos_run_all_shell_mentions_unified_governance_cockpit_runner() -> None:
    content = DEMOS_RUN_ALL_PATH.read_text(encoding="utf-8")

    assert "governance cockpit 内置验证 step" in content
    assert "python demos/tools/run_all_demos.py" in content
    assert "--list" in content
    assert "--only <step>" in content


def test_demos_agents_routes_governance_cockpit_runner_entrypoints() -> None:
    content = DEMOS_AGENTS_PATH.read_text(encoding="utf-8")

    assert "python3 demos/tools/run_all_demos.py --list" in content
    assert "python3 demos/tools/run_all_demos.py --only governance-cockpit" in content
    assert "bash demos/RUN_ALL.sh --only governance-cockpit" in content
    assert "tools/run_all_demos.py" in content


def test_demo_package_mentions_governance_cockpit_step_and_artifacts() -> None:
    content = DEMO_PACKAGE_PATH.read_text(encoding="utf-8")

    assert "Unified runner" in content
    assert "python demos/tools/run_all_demos.py" in content
    assert "python demos/tools/run_all_demos.py --list" in content
    assert "python demos/tools/run_all_demos.py --only governance-cockpit" in content
    assert "bash demos/RUN_ALL.sh --list" in content
    assert "bash demos/RUN_ALL.sh --only governance-cockpit" in content
    assert "governance-cockpit" in content
    assert "consumer-summary.html" in content
    assert "consumer-summary.json" in content
    assert "local_possession" in content
    assert "local_command" in content


def test_user_guides_agents_routes_cockpit_demo_assets() -> None:
    content = USER_GUIDES_AGENTS_PATH.read_text(encoding="utf-8")

    assert "36-governance-cockpit-demo.md" in content
    assert "37-governance-cockpit-demo-showcase.html" in content



def test_quarterly_review_template_covers_maturity_metrics_and_decisions() -> None:
    content = REVIEW_TEMPLATE_PATH.read_text(encoding="utf-8")

    assert "运行成熟度" in content
    assert "指标回顾" in content
    assert "风险接受与未完成项" in content
    assert "下季度决策" in content
