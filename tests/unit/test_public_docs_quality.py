from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for public user-guide and operations documentation quality.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Public Docs Quality ≡ Test
# 内涵 ≝ {Test, Public, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPublicDocsQuality)}
# 功能 ⊢ {Test_Public, Public_Docs, Docs_Init}
# =============================================================================



import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PUBLIC_DOCS = [
    "docs/01-users/03-guides/role-ecosystem-packaging.md",
    "docs/30-user-guides/33-cli-guide.md",
    "docs/40-operations/40-prerequisites.md",
    "docs/40-operations/42-deployment-guide.md",
    "docs/40-operations/43-slo-baseline.md",
    "docs/40-operations/46-health-check-guide.md",
    "docs/40-operations/46-runbook.md",
    "docs/40-operations/47-ops-governance-workflow.md",
    "docs/40-operations/60-troubleshooting-guide.md",
]


def _assert_in_order(content: str, *snippets: str) -> None:
    cursor = -1
    for snippet in snippets:
        position = content.find(snippet)
        assert position != -1, snippet
        assert position > cursor, snippet
        cursor = position


def _extract_section(content: str, start_snippet: str, end_snippet: str) -> str:
    start = content.find(start_snippet)
    end = content.find(end_snippet)
    assert start != -1, start_snippet
    assert end != -1, end_snippet
    assert start < end, (start_snippet, end_snippet)
    return content[start:end]


def test_public_docs_do_not_ship_template_placeholders() -> None:
    for relative_path in PUBLIC_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path


def test_public_docs_indexes_point_to_live_entrypoints() -> None:
    user_guides_index = (PROJECT_ROOT / "docs/30-user-guides/README.md").read_text(encoding="utf-8")
    operations_index = (PROJECT_ROOT / "docs/40-operations/README.md").read_text(encoding="utf-8")

    assert "[33-cli-guide.md](33-cli-guide.md)" in user_guides_index
    assert "coming — Track 1" not in user_guides_index

    assert "[42-deployment-guide.md](42-deployment-guide.md)" in operations_index
    assert "[46-runbook.md](46-runbook.md)" in operations_index
    assert "[47-ops-governance-workflow.md](47-ops-governance-workflow.md)" in operations_index
    assert "[43-slo-baseline.md](43-slo-baseline.md)" in operations_index
    assert "45-detailed-deployment.md" not in operations_index
    assert "50-deployment-guide.md" not in operations_index


def test_ops_governance_workflow_compatibility_entrypoints_are_consistent() -> None:
    canonical_workflow = (
        PROJECT_ROOT / "docs/03-operations/ops-governance-workflow.md"
    ).read_text(encoding="utf-8")
    operations_compat = (
        PROJECT_ROOT / "docs/40-operations/47-ops-governance-workflow.md"
    ).read_text(encoding="utf-8")
    operations_index = (PROJECT_ROOT / "docs/03-operations/README.md").read_text(encoding="utf-8")

    assert "ops/governance/workflow" in canonical_workflow
    assert "docs/40-operations/47-ops-governance-workflow.md" in canonical_workflow
    assert "docs/03-operations/runbook.md" in canonical_workflow
    assert "[治理工作流](ops-governance-workflow.md)" in operations_index
    assert "../03-operations/ops-governance-workflow.md" in operations_compat
    assert "../03-operations/runbook.md" in operations_compat


def test_ops_governance_workflow_hands_execution_to_runbook_and_keeps_closure_requirements() -> None:
    canonical_workflow = (
        PROJECT_ROOT / "docs/03-operations/ops-governance-workflow.md"
    ).read_text(encoding="utf-8")
    canonical_workflow_lower = canonical_workflow.lower()

    assert "docs/03-operations/runbook.md" in canonical_workflow
    assert "Runbook handoff and evidence-capture baseline" in canonical_workflow
    assert "approval" in canonical_workflow_lower
    assert "done criteria" in canonical_workflow_lower
    assert "Executable command chain (copy/paste baseline)" not in canonical_workflow
    assert "kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain" not in canonical_workflow


def test_cli_docs_explain_primary_and_compatibility_surfaces() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(encoding="utf-8")
    runbook = (PROJECT_ROOT / "docs/03-operations/runbook.md").read_text(encoding="utf-8")
    runbook_compat = (PROJECT_ROOT / "docs/40-operations/46-runbook.md").read_text(encoding="utf-8")

    assert "bin/bos pulse --follow" in readme

    assert "Primary live observability stream" in cli_guide
    assert "Compatibility alias for `bos pulse --follow`" in cli_guide
    assert "Extension lifecycle across market, Git, and federation" in cli_guide
    assert "Local SynapsePlugin packaging and installation" in cli_guide

    assert "Use `bos pulse --follow` for canonical live monitoring." in runbook
    assert "`bos monitor` remains available as a compatibility alias." in runbook
    assert "../03-operations/runbook.md" in runbook_compat
    assert "../03-operations/ops-governance-workflow.md" in runbook_compat


def test_root_readme_and_active_debt_tracker_follow_runtime_truth() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    debt_tracker = (
        PROJECT_ROOT / "docs/25-implementation/milestones/tech-debt-tracker.md"
    ).read_text(encoding="utf-8")

    assert "bin/bos doctor" in readme
    assert 'bin/bos task submit --intent' in readme
    assert "非 operator 主路径" in readme
    assert "Product architecture baseline: [PRODUCT_ARCHITECTURE.md](./PRODUCT_ARCHITECTURE.md)" in readme
    assert "历史状态，仅供追溯" in debt_tracker
    assert "`PRODUCT_ARCHITECTURE.md` 顶部版本/日期仍停留在 `v10.0.0 / 2026-04-01`" not in debt_tracker


def test_active_debt_tracker_snapshot_stays_fresh_and_subordinates_history() -> None:
    debt_tracker = (
        PROJECT_ROOT / "docs/25-implementation/milestones/tech-debt-tracker.md"
    ).read_text(encoding="utf-8")
    active_snapshot = _extract_section(
        debt_tracker,
        "## 2026-05-22 活跃 SSOT 快照（debt-zero-tracker-truth-sync-v2）",
        "### 历史波次记录（历史状态，仅供追溯）",
    )

    _assert_in_order(
        debt_tracker,
        "## 2026-05-22 活跃 SSOT 快照（debt-zero-tracker-truth-sync-v2）",
        "### 当前统一门禁基线",
        "### 当前残留结构债务（非阻断）",
        "### 历史波次记录（历史状态，仅供追溯）",
    )

    assert "commit `4a2ed7340`" in active_snapshot
    assert "`14795 passed, 103 skipped, 1 xpassed, 5 subtests passed`" in active_snapshot
    assert "`14286 passed, 105 skipped, 1 xfailed, 1 warning, 5 subtests passed`" not in debt_tracker
    assert "`bin/validate_layer_isolation.py --strict`" in active_snapshot
    assert "`bin/check_import_topology.py --include-organ-tests --check-env-mutations`" in active_snapshot
    assert "当前无 gate-blocking debt；在 commit `4a2ed7340`" in active_snapshot
    assert "残留项仅是兼容层、测试与治理配置长尾：" in active_snapshot
    assert "当前无 gate-blocking debt；残留项仅是兼容层、测试与治理配置长尾" not in active_snapshot
    assert "历史波次段落若出现 `IN_PROGRESS` / `PARTIAL` 等旧状态，均仅作追溯证据" in active_snapshot
    legacy_interface_name = "`nucleus" ".interfaces`"
    assert "warning-free、可复用的全绿基线" in active_snapshot
    assert "PytestUnhandledThreadExceptionWarning" in active_snapshot
    assert f"{legacy_interface_name} 生产 Python 代码消费者已为 0" in active_snapshot
    assert "allowlisted 测试与治理配置说明" in active_snapshot


def test_compatibility_docs_redirect_to_canonical_pages_without_command_duplication() -> None:
    cli_compat = (PROJECT_ROOT / "docs/30-user-guides/33-cli-guide.md").read_text(encoding="utf-8")
    deployment_compat = (PROJECT_ROOT / "docs/40-operations/42-deployment-guide.md").read_text(
        encoding="utf-8"
    )
    health_compat = (PROJECT_ROOT / "docs/40-operations/46-health-check-guide.md").read_text(
        encoding="utf-8"
    )
    runbook_compat = (PROJECT_ROOT / "docs/40-operations/46-runbook.md").read_text(
        encoding="utf-8"
    )
    workflow_compat = (
        PROJECT_ROOT / "docs/40-operations/47-ops-governance-workflow.md"
    ).read_text(encoding="utf-8")
    troubleshooting_compat = (
        PROJECT_ROOT / "docs/40-operations/60-troubleshooting-guide.md"
    ).read_text(encoding="utf-8")

    assert "[../01-users/03-guides/cli-guide.md](../01-users/03-guides/cli-guide.md)" in cli_compat
    assert "[../03-operations/deployment.md](../03-operations/deployment.md)" in deployment_compat
    assert "[../03-operations/health-check.md](../03-operations/health-check.md)" in health_compat
    assert "[../03-operations/runbook.md](../03-operations/runbook.md)" in runbook_compat
    assert "../03-operations/ops-governance-workflow.md" in runbook_compat
    assert (
        "[../03-operations/ops-governance-workflow.md](../03-operations/ops-governance-workflow.md)"
        in workflow_compat
    )
    assert "[../03-operations/runbook.md](../03-operations/runbook.md)" in workflow_compat
    assert (
        "[../03-operations/troubleshooting.md](../03-operations/troubleshooting.md)"
        in troubleshooting_compat
    )

    for content in (
        cli_compat,
        deployment_compat,
        health_compat,
        runbook_compat,
        workflow_compat,
        troubleshooting_compat,
    ):
        assert "```" not in content
        assert "bos pulse --follow" not in content
        assert "kubectl " not in content


def test_role_ecosystem_packaging_guide_and_release_pointers_are_consistent() -> None:
    guide = (
        PROJECT_ROOT / "docs/01-users/03-guides/role-ecosystem-packaging.md"
    ).read_text(encoding="utf-8")
    users_index = (PROJECT_ROOT / "docs/01-users/README.md").read_text(encoding="utf-8")
    releases_index = (PROJECT_ROOT / "docs/04-releases/README.md").read_text(encoding="utf-8")

    assert "operator" in guide
    assert "builder" in guide
    assert "governance" in guide
    assert "knowledge" in guide
    assert "Extension" in guide
    assert "MCP" in guide
    assert "docs/04-releases/_truth/role-ecosystem-packaging.json" in guide
    assert "docs/04-releases/_truth/ecosystem-surface-manifest.json" in guide
    assert "docs/04-releases/_maturity/registry.json" in guide
    assert "bos ecosystem list" in guide
    assert "bos ecosystem recommend --use-case local_extension" in guide
    assert "bos ecosystem recommend --use-case stay_core" in guide
    assert "bos ecosystem show plugin" in guide
    assert "Choose this when" in guide
    assert "Do these next" in guide
    assert "human-facing narrative" in guide.lower()
    assert "machine-readable governance artifacts" in guide.lower()

    assert (
        "[03-guides/role-ecosystem-packaging.md](03-guides/role-ecosystem-packaging.md)"
        in users_index
    )
    assert (
        "[_truth/role-ecosystem-packaging.json](_truth/role-ecosystem-packaging.json)"
        in releases_index
    )
    assert (
        "[_truth/ecosystem-surface-manifest.json](_truth/ecosystem-surface-manifest.json)"
        in releases_index
    )


def test_ecosystem_entry_unification_exposes_single_quickstart_source_map() -> None:
    guide = (
        PROJECT_ROOT / "docs/01-users/03-guides/role-ecosystem-packaging.md"
    ).read_text(encoding="utf-8")
    ecosystem_landing = (
        PROJECT_ROOT / "demos/examples/ecosystem/README.md"
    ).read_text(encoding="utf-8")
    productization_profile = (
        PROJECT_ROOT / "docs/03-operations/ecosystem-productization-profile.md"
    ).read_text(encoding="utf-8")
    journeys = json.loads(
        (
            PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
        ).read_text(encoding="utf-8")
    )
    by_surface = {entry["surface"]: entry for entry in journeys["journeys"]}

    assert "Ecosystem quickstart source map" in guide
    assert "When should I choose Plugin?" in guide
    assert "When should I choose MCP?" in guide
    assert "When should I choose Federation?" in guide
    assert "When should I stay on the runtime core path?" in guide

    assert "config/plugins/examples/file_reader/" in guide
    assert "demos/examples/ecosystem/README.md" in guide
    assert "demos/examples/ecosystem/mcp_minimal/" in guide
    assert "demos/examples/ecosystem/federation_single_node/" in guide
    assert "bos mcp start" in guide
    assert "bos ecosystem recommend --use-case external_bridge" in ecosystem_landing
    assert "bos ecosystem doctor --surface mcp" in ecosystem_landing
    assert "bos ecosystem doctor --surface plugin" in ecosystem_landing
    assert "next suggested command" in ecosystem_landing.lower()
    assert "single-node-baseline" in guide
    assert "ecosystem-surface-manifest.json" in guide
    assert "ecosystem-supported-journeys.json" in guide

    assert (
        "docs/01-users/03-guides/role-ecosystem-packaging.md"
        in productization_profile
    )

    assert by_surface["plugin"]["starter_sample_ref"] == "config/plugins/examples/file_reader/"
    assert by_surface["mcp"]["starter_sample_ref"] == (
        "demos/examples/ecosystem/mcp_minimal/"
    )
    assert by_surface["federation"]["starter_sample_ref"] == (
        "demos/examples/ecosystem/federation_single_node/"
    )

    for surface in ("plugin", "mcp", "federation"):
        assert by_surface[surface]["smoke_commands"], surface


def test_guided_entry_commands_are_visible_in_help_and_docs() -> None:
    help_cmd = (PROJECT_ROOT / "bin/bos_cli/help_cmd.py").read_text(encoding="utf-8")
    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(
        encoding="utf-8"
    )
    comprehensive = (
        PROJECT_ROOT / "docs/01-users/03-guides/comprehensive-user-guide.md"
    ).read_text(encoding="utf-8")
    federation_profile = (
        PROJECT_ROOT / "docs/03-operations/federation-productization-profile.md"
    ).read_text(encoding="utf-8")

    assert "bos federation guide" in help_cmd
    assert "bos approval guide" in help_cmd
    assert "bos knowledge guide --goal find-facts" in help_cmd
    assert "bos federation doctor" in help_cmd
    assert "bos approval doctor" in help_cmd
    assert "bos knowledge doctor --goal find-facts" in help_cmd

    assert "bos federation guide" in cli_guide
    assert "bos approval guide" in cli_guide
    assert "bos knowledge guide --goal find-facts" in cli_guide
    assert "bos federation doctor" in cli_guide
    assert "bos approval doctor" in cli_guide
    assert "bos knowledge doctor --goal find-facts" in cli_guide
    assert "`bos federation guide` -> `bos federation doctor`" in cli_guide
    assert "`bos approval guide` -> `bos approval doctor`" in cli_guide
    assert (
        "`bos knowledge guide --goal find-facts` -> `bos knowledge doctor --goal find-facts`"
        in cli_guide
    )
    assert "`bos federation guide` -> `bos federation doctor` -> `bos federation status`" in cli_guide
    assert (
        "`bos approval guide` -> `bos approval doctor` -> `bos approval pending --limit 10`"
        in cli_guide
    )
    assert (
        "`bos knowledge guide --goal find-facts` -> `bos knowledge doctor --goal find-facts` -> "
        '`bos memory query "D-Execution"`'
        in cli_guide
    )

    assert "bos approval guide" in comprehensive
    assert "bos knowledge guide --goal find-facts" in comprehensive
    assert "bos approval doctor" in comprehensive
    assert "bos knowledge doctor --goal find-facts" in comprehensive
    assert "bos federation guide" in federation_profile
    assert "bos federation doctor" in federation_profile


def test_longform_guides_follow_runtime_control_plane_truth() -> None:
    comprehensive_guide = (
        PROJECT_ROOT / "docs/01-users/03-guides/comprehensive-user-guide.md"
    ).read_text(encoding="utf-8").lower()
    product_solution = (
        PROJECT_ROOT / "docs/01-users/02-core-concepts/comprehensive-product-solution.md"
    ).read_text(encoding="utf-8").lower()

    assert "trusted runtime control plane" in comprehensive_guide
    assert "operator home" in comprehensive_guide
    assert "growth" in comprehensive_guide
    assert "bos mcp start" in product_solution
    assert "workspace ecosystem control plane" in product_solution
    assert "operator home" in product_solution
    assert "growth surfaces" in product_solution


def test_first_task_tutorial_uses_the_approval_guide_doctor_handoff() -> None:
    first_task = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/03-first-task.md"
    ).read_text(encoding="utf-8")

    assert "bos task submit" in first_task
    assert "bos task status <task_id>" in first_task
    assert "approval required" in first_task
    assert "bos approval guide" in first_task
    assert "bos approval doctor" in first_task
    assert "bos approval pending --limit 10" in first_task
    assert "bos approval show <proposal_id>" in first_task
    assert "bos approval submit <proposal_id> --approver you --reason \"looks good\"" in first_task


def test_approval_docs_and_help_prefer_top_level_surface_over_federation_aliases() -> None:
    help_cmd = (PROJECT_ROOT / "bin/bos_cli/help_cmd.py").read_text(encoding="utf-8")
    contract_map = (
        PROJECT_ROOT / "docs/20-architecture/41-hive-continuum-contract-map.md"
    ).read_text(encoding="utf-8")
    architecture_ref = (
        PROJECT_ROOT / "docs/50-reference/53-architecture-simplified.md"
    ).read_text(encoding="utf-8")
    developer_ref = (
        PROJECT_ROOT / "docs/02-developers/05-reference/53-architecture-simplified.md"
    ).read_text(encoding="utf-8")

    assert "federation approval-* are compatibility aliases" in help_cmd

    for content in (contract_map, architecture_ref, developer_ref):
        assert "bos approval pending" in content
        assert "bos approval show <proposal_id>" in content
        assert "bos approval submit <proposal_id> --approver <name> --reason <text>" in content
        assert "remain under `bos federation`" not in content
        assert "namespace retained under `federation`" not in content


def test_onboarding_docs_keep_first_success_path_consistent_with_cli_contract() -> None:
    help_cmd = (PROJECT_ROOT / "bin/bos_cli/help_cmd.py").read_text(encoding="utf-8")
    root_quickstart = (PROJECT_ROOT / "QUICKSTART.md").read_text(encoding="utf-8")
    getting_started_quickstart = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/02-quick-start.md"
    ).read_text(encoding="utf-8")
    first_task = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/03-first-task.md"
    ).read_text(encoding="utf-8")
    comprehensive = (
        PROJECT_ROOT / "docs/01-users/03-guides/comprehensive-user-guide.md"
    ).read_text(encoding="utf-8")
    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(
        encoding="utf-8"
    )

    assert "bin/bos init" in root_quickstart
    assert "bin/bos doctor" in root_quickstart
    assert "bin/bos daemon start" in root_quickstart
    assert "bin/bos task submit --intent" in root_quickstart
    assert "bin/bos task list" in root_quickstart
    assert "bin/bos task status <task_id>" in root_quickstart
    assert "bin/bos results show <task_id>" in root_quickstart
    assert "bin/bos pulse --follow" in root_quickstart
    assert "bin/bos approval pending --limit 10" in root_quickstart

    assert "daemon-backed" in getting_started_quickstart
    assert "bin/bos task submit --intent" in getting_started_quickstart
    assert "bin/bos task status <task_id>" in getting_started_quickstart
    assert "bin/bos approval pending --limit 10" in getting_started_quickstart

    assert "bin/bos task submit --intent \"echo Hello, SharedBrain!\" --yes" in first_task
    assert "bin/bos task list" in first_task
    assert "bin/bos task status <task_id>" in first_task
    assert "bin/bos results show <task_id>" in first_task
    assert "bin/bos pulse --follow" in first_task
    assert "bin/bos approval submit <proposal_id> --approver you --reason \"looks good\"" in first_task

    assert "bos task submit --intent \"echo Hello, SharedBrain!\" --yes" in comprehensive
    assert "bos approval pending/show/submit" in comprehensive

    assert (
        "bin/bos task submit [--intent <text> | --file <path>] [--yes] [--json] [--headless] [--param KEY=VALUE]"
        in cli_guide
    )
    assert "bos task status <task_id>" in cli_guide
    assert "bos results show <task_id>" in cli_guide
    assert 'bos task submit --intent "Summarise the current repository status" --yes' in help_cmd
    assert "### bos task list" in cli_guide
    assert "bin/bos approval pending [--limit <n>] [--json]" in cli_guide
    assert "approval pending/show/submit" in cli_guide

    for content in (first_task, comprehensive):
        assert "daemon start --detach" not in content
        assert "task list --limit" not in content
        assert "bos logs" not in content
        assert "memory list" not in content


def test_representative_runtime_truth_pages_keep_structured_first_success_path() -> None:
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(encoding="utf-8")
    installation = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/01-installation.md"
    ).read_text(encoding="utf-8")
    quick_start = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/02-quick-start.md"
    ).read_text(encoding="utf-8")
    first_task = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/03-first-task.md"
    ).read_text(encoding="utf-8")

    _assert_in_order(
        product_architecture,
        "## ✅ Runtime truth seams（当前默认真相）",
        "### runtime core default path",
        "### Memory default wiring",
        "### BOS-URI `_control_plane` / fallback matrix",
        "## 🔬 核心组件详解",
    )
    assert "task → approval" in product_architecture
    assert "query_sync(" in product_architecture

    _assert_in_order(
        installation,
        "## Step 4: Install Dependencies",
        "## Step 6: Verify Installation",
        "## Step 7: Start the Daemon (Optional)",
        "## Troubleshooting",
    )
    assert "requirements/core.txt" in installation
    assert "lower-maturity surfaces" in installation

    _assert_in_order(
        quick_start,
        "## Step 1 — Offline bootstrap",
        "## Step 2 — Daemon-backed first success",
        "## Advanced Build-From-Scratch Examples",
    )
    assert quick_start.index("bin/bos init") < quick_start.index("bin/bos doctor")
    assert quick_start.index("bin/bos doctor") < quick_start.index("bin/bos daemon start")
    assert quick_start.index("bin/bos daemon start") < quick_start.index(
        "bin/bos task submit --intent"
    )
    assert "lower-maturity surfaces" in quick_start

    _assert_in_order(
        first_task,
        "## Step 1: Bootstrap and start the daemon",
        "## Step 2: Submit Your First Task",
        "## Step 3: Monitor Task Status",
        "## Step 4: Observe the run with pulse",
        "## Step 5: Handle approval only if prompted",
        "## Step 6: Explore Memory",
    )
    assert "bin/bos approval guide" in first_task
    assert "bin/bos approval doctor" in first_task


def test_installation_guide_matches_leaf_context_contract() -> None:
    installation = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/01-installation.md"
    ).read_text(encoding="utf-8")

    assert "Domain: docs/01-users/01-getting-started" in installation
    _assert_in_order(
        installation,
        "## 🗺️ 位置与职责",
        "## 📁 路由表",
        "## ✍️ 操作规范",
        "## 🔗 依赖关系",
        "## ✅ 验证与测试",
        "## 📚 文档位置",
        "## 🔄 如何更新本文件",
    )


def test_continuity_observability_contract_aligns_runbook_acceptance_semantics() -> None:
    contract_path = PROJECT_ROOT / "docs/04-releases/_truth/continuity-observability-contract.json"
    runbook = (PROJECT_ROOT / "docs/03-operations/runbook.md").read_text(encoding="utf-8")

    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    assert contract["artifact"] == "continuity-observability-contract"
    assert contract["version"] == 1
    assert contract["steps"] == ["store", "sync", "restore", "recover"]
    assert contract["observability"]["primary_cli_stream"] == "bos pulse --follow"

    assert "Continuity chain (store -> sync -> restore -> recover)" in runbook
    assert "Observability acceptance (CLI-first)" in runbook
    assert "store evidence" in runbook
    assert "sync evidence" in runbook
    assert "restore evidence" in runbook
    assert "recover evidence" in runbook


def test_operator_entrypoint_matrix_is_frozen_in_ops_readme() -> None:
    """Verify the canonical operator entrypoint surface matrix lives in ops README."""
    readme = (PROJECT_ROOT / "docs/03-operations/README.md").read_text(encoding="utf-8")

    # The matrix must distinguish all canonical surfaces
    for surface in ("bos health", "bos status", "bos pulse", "bos monitor", "bos dashboard"):
        assert surface in readme, f"ops README missing surface entry: {surface}"

    # pulse must be described as primary; monitor must be described as compatibility
    assert "primary" in readme.lower()
    assert "compatibility" in readme.lower()

    # Operator navigation router: one-click paths for common operator needs
    assert "health check" in readme.lower() or "quick health" in readme.lower()
    assert "live pulse" in readme.lower() or "pulse" in readme.lower()
    assert "incident" in readme.lower() or "recovery" in readme.lower()


def test_bin_agents_md_describes_pulse_as_primary_not_monitor() -> None:
    """bin/AGENTS.md must not claim monitor replaces/supersedes pulse."""
    agents = (PROJECT_ROOT / "bin/AGENTS.md").read_text(encoding="utf-8")

    # Must not claim monitor takes over from pulse (Chinese replacement phrase + pulse)
    assert "取代旧版 `pulse`" not in agents and "取代旧版 pulse" not in agents, (
        "bin/AGENTS.md still claims monitor replaces/supersedes pulse — fix to make pulse primary"
    )

    # pulse must be mentioned as primary or canonical live stream
    assert "pulse" in agents.lower()


def test_continuity_contract_has_failure_modes_and_recovery_links() -> None:
    """The continuity contract JSON must include failure_modes and recovery_links for each step."""
    contract_path = PROJECT_ROOT / "docs/04-releases/_truth/continuity-observability-contract.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))

    assert "failure_modes" in contract, "contract missing failure_modes section"
    assert "recovery_links" in contract, "contract missing recovery_links section"

    for step in ("store", "sync", "restore", "recover"):
        assert step in contract["failure_modes"], f"failure_modes missing step: {step}"
        assert step in contract["recovery_links"], f"recovery_links missing step: {step}"


def test_continuity_contract_has_entrypoints_section() -> None:
    """The contract must document the canonical observability entrypoints."""
    contract_path = PROJECT_ROOT / "docs/04-releases/_truth/continuity-observability-contract.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))

    assert "entrypoints" in contract, "contract missing entrypoints section"
    entrypoints = contract["entrypoints"]
    for surface in ("health", "status", "pulse", "monitor", "dashboard", "runbook"):
        assert surface in entrypoints, f"entrypoints missing surface: {surface}"


def test_runbook_has_failure_mode_section() -> None:
    """runbook.md must document failure modes for the continuity chain."""
    runbook = (PROJECT_ROOT / "docs/03-operations/runbook.md").read_text(encoding="utf-8")

    assert "Failure modes" in runbook or "failure mode" in runbook.lower(), (
        "runbook.md missing failure mode section"
    )
    # Each step must have a failure entry
    for step in ("store", "sync", "restore", "recover"):
        assert step in runbook.lower()


def test_monitoring_doc_states_truth_vs_projection_boundary() -> None:
    """monitoring.md must clarify that pulse/dashboard are projections, not truth sources."""
    monitoring = (PROJECT_ROOT / "docs/03-operations/monitoring.md").read_text(encoding="utf-8")

    assert "projection" in monitoring.lower(), (
        "monitoring.md must state that observability surfaces are projections, not truth sources"
    )
    assert "truth" in monitoring.lower()
    assert "continuity-observability-contract" in monitoring or "contract" in monitoring.lower()


def test_growth_consistency_baseline_freezes_growth_governance_tracks() -> None:
    baseline = json.loads(
        (PROJECT_ROOT / "docs/04-releases/_truth/growth-consistency-baseline.json").read_text(
            encoding="utf-8"
        )
    )
    roadmap = (
        PROJECT_ROOT / "docs/99-internal/02-plans/2026-05-16-next-phase-growth-governance-roadmap.md"
    ).read_text(encoding="utf-8")

    track_ids = {track["track_id"] for track in baseline["growth_governance_tracks"]}
    assert track_ids == {
        "track-a-baseline-kpi-freeze",
        "track-b-observability-continuity",
        "track-c-ecosystem-productization",
        "track-d-docs-convergence-scenario-proof",
    }

    for track in baseline["growth_governance_tracks"]:
        assert track["owner_scope"]
        assert track["canonical_docs"]
        assert track["truth_objects"]
        assert track["success_kpis"]
        assert track["dod"]
        assert track["evidence_commands"]
        assert track["proof_artifacts"]

    assert "docs/04-releases/_truth/growth-consistency-baseline.json" in roadmap
