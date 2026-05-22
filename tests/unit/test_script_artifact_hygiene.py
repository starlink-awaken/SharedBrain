from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guard script helper reproducibility and generated artifact hygiene.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Script Artifact Hygiene ≡ Test
# 内涵 ≝ {Test, Script, Artifact, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestScriptArtifactHygiene)}
# 功能 ⊢ {Test_Script, Script_Artifact, Artifact_Init}
# =============================================================================



import json
import subprocess
import sys
from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

ROOT = Path(__file__).resolve().parents[2]
_TOP_LEVEL_BUILD_ARTIFACT_DIRS = {"graphify-out", "site"}


def _has_frontmatter(path: Path) -> bool:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("#!"):
        lines = lines[1:]
    return len(lines) >= 2 and lines[0] == "# ---"


def _tracked_top_level_python_dirs() -> set[str]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    dirs_with_python: set[str] = set()
    for line in result.stdout.splitlines():
        rel = line.strip()
        if not rel or "/" not in rel:
            continue
        if not rel.endswith(".py"):
            continue
        top = rel.split("/", 1)[0]
        if top.startswith(".") or top in _TOP_LEVEL_BUILD_ARTIFACT_DIRS:
            continue
        dirs_with_python.add(top)
    return dirs_with_python


def test_new_script_helpers_have_frontmatter() -> None:
    """New script helpers must carry B-OS frontmatter even outside runtime organs."""
    helper_paths = [
        ROOT / "scripts" / "autonomous_planner.py",
        ROOT / "scripts" / "migrate_timestamps.py",
        ROOT / "scripts" / "personal_ingest" / "tracker.py",
    ]

    missing = [path.as_posix() for path in helper_paths if not _has_frontmatter(path)]

    assert not missing, "Script helpers missing YAML frontmatter: " + ", ".join(missing)


def test_workflow_modules_have_frontmatter() -> None:
    """Canonical workflow modules must carry B-OS frontmatter before source control."""
    workflow_root = ROOT / "workflows"
    if not workflow_root.exists():
        return

    missing = [
        path.as_posix()
        for path in workflow_root.rglob("*.py")
        if "__pycache__" not in path.parts and not _has_frontmatter(path)
    ]

    assert not missing, "Workflow modules missing YAML frontmatter: " + ", ".join(missing)


def test_personal_ingest_pipeline_imports_tracker_without_sys_path_mutation() -> None:
    """The pipeline must not require sys.path mutation to load its tracker helper."""
    source = (ROOT / "workflows" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from scripts.personal_ingest.tracker import" not in source
    assert "from .tracker import get_changed_files, mark_synced" in source


def test_td021_batch_a_scripts_use_shared_bootstrap_helper() -> None:
    """TD-021 batch A scripts must route import bootstrap through scripts.bootstrap."""
    targets = [
        ROOT / "scripts" / "inject_conflicting_facts.py",
        ROOT / "scripts" / "inject_longevity_facts.py",
        ROOT / "scripts" / "verify_dlq_routing.py",
        ROOT / "scripts" / "verify_eu_preallocation.py",
    ]

    for path in targets:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert "ensure_project_root_on_sys_path" in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines), path.as_posix()
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines), path.as_posix()


def test_factgraph_injection_entrypoints_use_shared_access_seam() -> None:
    """FactGraph injection/verification entrypoints must use the shared access seam."""
    targets = [
        ROOT / "scripts" / "inject_conflicting_facts.py",
        ROOT / "scripts" / "inject_longevity_facts.py",
        ROOT / "scripts" / "update_coffee_consensus.py",
        ROOT / "scripts" / "verify_coffee_consensus.py",
        ROOT / "scripts" / "verify_knowledge_injection.py",
        ROOT / "workflows" / "personal_ingest" / "ingest_to_factgraph.py",
    ]

    missing_access_imports: list[str] = []
    direct_factgraph_imports: list[str] = []
    raw_sqlite_usage: list[str] = []
    sys_path_mutations: list[str] = []
    for path in targets:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        if "organs.D_Memory.organs.fact_graph_access" not in source:
            missing_access_imports.append(path.as_posix())
        if "from organs.D_Memory.organs.fact_graph import FactGraph" in source:
            direct_factgraph_imports.append(path.as_posix())
        if "sqlite3" in source:
            raw_sqlite_usage.append(path.as_posix())
        if any(line.lstrip().startswith("sys.path.insert(") for line in lines):
            sys_path_mutations.append(path.as_posix())

    assert not missing_access_imports, (
        "FactGraph entrypoints must import the shared access seam: "
        + ", ".join(missing_access_imports)
    )
    assert not direct_factgraph_imports, (
        "FactGraph entrypoints must not import FactGraph directly: "
        + ", ".join(direct_factgraph_imports)
    )
    assert not raw_sqlite_usage, (
        "FactGraph entrypoints must not bypass the shared access seam with sqlite3: "
        + ", ".join(raw_sqlite_usage)
    )
    assert not sys_path_mutations, (
        "FactGraph entrypoints must not mutate sys.path directly: "
        + ", ".join(sys_path_mutations)
    )


def test_script_workflow_compat_modules_delegate_to_workflows() -> None:
    """Migrated script packages should be compatibility facades over workflows."""
    import importlib

    public_bindings = [
        ("scripts.perception.fact_injector", "workflows.perception.fact_injector", "inject_facts"),
        ("scripts.perception.run_perception", "workflows.perception.run_perception", "run_perceive"),
        ("scripts.perception.scrape", "workflows.perception.scrape", "scrape_url"),
        ("scripts.perception.search", "workflows.perception.search", "web_search"),
        ("scripts.reflection.bridge", "workflows.reflection.bridge", "run_reflect"),
        ("scripts.planner_state", "workflows.planner_state", "get_resume_state"),
    ]

    offenders = []
    for script_module_name, workflow_module_name, binding_name in public_bindings:
        script_module = importlib.import_module(script_module_name)
        workflow_module = importlib.import_module(workflow_module_name)
        if getattr(script_module, binding_name) is not getattr(workflow_module, binding_name):
            offenders.append(f"{script_module_name}.{binding_name}")

    assert not offenders, "Script compatibility modules must delegate to workflows: " + ", ".join(offenders)


def test_reflection_bridge_uses_fact_graph_path_seam() -> None:
    """Reflection workflow must resolve FactGraph paths through the shared D-Memory seam."""
    source = (ROOT / "workflows" / "reflection" / "bridge.py").read_text(encoding="utf-8")

    assert "from organs.D_Memory.organs.fact_graph_access import (" in source
    assert "resolve_fact_graph_db_path" in source
    assert 'DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")' not in source


def test_reflection_bridge_delegates_retrospective_persistence_policy() -> None:
    """Reflection workflow must not own degraded retrospective persistence details."""
    source = (ROOT / "workflows" / "reflection" / "bridge.py").read_text(encoding="utf-8")

    assert "record_reflection_retrospective" in source
    assert "retrospective_fallback.json" not in source


def test_reflection_bridge_detect_patterns_uses_shared_fact_graph_query_seam() -> None:
    """Reflection workflow must not own raw FactGraph SQL query logic."""
    source = (ROOT / "workflows" / "reflection" / "bridge.py").read_text(encoding="utf-8")

    assert "find_patterns_with_fallback" in source
    assert "sqlite3.connect(" not in source


def test_reflection_bridge_tests_use_monkeypatch_for_degraded_flags() -> None:
    """Reflection bridge tests must not mutate degraded-mode flags directly."""
    source = (ROOT / "workflows" / "reflection" / "test_bridge.py").read_text(encoding="utf-8")

    assert "monkeypatch.setattr(self.module, \"_HAS_RETRO\", False)" in source
    assert "monkeypatch.setattr(self.module, \"_HAS_LESSON_CACHE\", False)" in source
    assert "monkeypatch.setattr(self.module, \"_HAS_PATTERN\", False)" in source
    assert "self.module._HAS_RETRO = False" not in source
    assert "self.module._HAS_LESSON_CACHE = False" not in source
    assert "self.module._HAS_PATTERN = False" not in source


def test_script_scenario_modules_delegate_to_workflows() -> None:
    """Migrated scenario scripts should be facades over canonical workflows."""
    import importlib

    public_bindings = [
        ("scripts.scenario2.apply_weighted_merge", "workflows.scenario2.apply_weighted_merge", "load_and_weight"),
        ("scripts.scenario2.apply_weighted_merge", "workflows.scenario2.apply_weighted_merge", "apply_weights"),
        ("scripts.scenario2.detect_conflicts", "workflows.scenario2.detect_conflicts", "get_all_conflicts"),
        ("scripts.scenario2.inject_personal_conflicts", "workflows.scenario2.inject_personal_conflicts", "inject_conflicts"),
        ("scripts.scenario2.recall_verification", "workflows.scenario2.recall_verification", "run_verification"),
        ("scripts.scenario2.run_council_deliberation", "workflows.scenario2.run_council_deliberation", "run_deterministic_council"),
        ("scripts.scenario2.run_pipeline", "workflows.scenario2.run_pipeline", "phase1_inject"),
        ("scripts.scenario3.insight_generator", "workflows.scenario3.insight_generator", "analyze_facts"),
        ("scripts.scenario3.knowledge_retriever", "workflows.scenario3.knowledge_retriever", "retrieve"),
        ("scripts.scenario3.task_decomposer", "workflows.scenario3.task_decomposer", "decompose"),
        ("scripts.scenario3.run_pipeline", "workflows.scenario3.run_pipeline", "phase1_decompose"),
    ]

    offenders = []
    for script_module_name, workflow_module_name, binding_name in public_bindings:
        script_module = importlib.import_module(script_module_name)
        workflow_module = importlib.import_module(workflow_module_name)
        if getattr(script_module, binding_name) is not getattr(workflow_module, binding_name):
            offenders.append(f"{script_module_name}.{binding_name}")

    assert not offenders, "Scenario script modules must delegate to workflows: " + ", ".join(offenders)


def test_workflow_scenario_pipelines_use_canonical_child_scripts() -> None:
    """Canonical scenario pipelines must not shell out through script facades."""
    scenario2_source = (ROOT / "workflows" / "scenario2" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )
    scenario3_source = (ROOT / "workflows" / "scenario3" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert "scripts/scenario2/" not in scenario2_source
    assert "workflows/scenario2/" in scenario2_source
    assert '["python3",' not in scenario2_source
    assert "[sys.executable," in scenario2_source

    assert "scripts/scenario3/" not in scenario3_source
    assert "workflows/scenario3/" in scenario3_source
    assert '["python3",' not in scenario3_source
    assert "[sys.executable," in scenario3_source


def test_script_personal_ingest_modules_delegate_to_workflows() -> None:
    """Migrated personal-ingest scripts should be facades over canonical workflows."""
    import importlib

    public_bindings = [
        ("scripts.personal_ingest.parse_wechat", "workflows.personal_ingest.parse_wechat", "parse_line"),
        ("scripts.personal_ingest.parse_wechat", "workflows.personal_ingest.parse_wechat", "parse_file"),
        ("scripts.personal_ingest.parse_wechat", "workflows.personal_ingest.parse_wechat", "to_jsonld"),
        ("scripts.personal_ingest.parse_notes", "workflows.personal_ingest.parse_notes", "parse_markdown"),
        ("scripts.personal_ingest.parse_notes", "workflows.personal_ingest.parse_notes", "parse_file"),
        ("scripts.personal_ingest.parse_notes", "workflows.personal_ingest.parse_notes", "to_jsonld"),
        ("scripts.personal_ingest.parse_bookmarks", "workflows.personal_ingest.parse_bookmarks", "parse_file"),
        ("scripts.personal_ingest.parse_bookmarks", "workflows.personal_ingest.parse_bookmarks", "to_jsonld"),
        ("scripts.personal_ingest.ingest_to_factgraph", "workflows.personal_ingest.ingest_to_factgraph", "inject_jsonld"),
        ("scripts.personal_ingest.tracker", "workflows.personal_ingest.tracker", "needs_sync"),
        ("scripts.personal_ingest.tracker", "workflows.personal_ingest.tracker", "mark_synced"),
        ("scripts.personal_ingest.tracker", "workflows.personal_ingest.tracker", "get_changed_files"),
        ("scripts.personal_ingest.run_pipeline", "workflows.personal_ingest.run_pipeline", "phase1_extract"),
        ("scripts.personal_ingest.run_pipeline", "workflows.personal_ingest.run_pipeline", "phase2_ingest"),
        ("scripts.personal_ingest.run_pipeline", "workflows.personal_ingest.run_pipeline", "phase3_verify"),
    ]

    offenders = []
    for script_module_name, workflow_module_name, binding_name in public_bindings:
        script_module = importlib.import_module(script_module_name)
        workflow_module = importlib.import_module(workflow_module_name)
        if getattr(script_module, binding_name) is not getattr(workflow_module, binding_name):
            offenders.append(f"{script_module_name}.{binding_name}")

    assert not offenders, "Personal-ingest script modules must delegate to workflows: " + ", ".join(offenders)


def test_workflow_personal_ingest_pipeline_uses_canonical_child_scripts() -> None:
    """Canonical personal-ingest pipeline must not shell out through script facades."""
    source = (ROOT / "workflows" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert "scripts/personal_ingest/" not in source
    assert "workflows/personal_ingest/" in source


def test_personal_ingest_pipeline_uses_current_python_for_child_scripts() -> None:
    """Child parser subprocesses must run with the active virtualenv interpreter."""
    source = (ROOT / "workflows" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert '["python3",' not in source
    assert "[sys.executable," in source


def test_personal_ingest_script_parser_entrypoints_execute_from_file_paths(
    tmp_path: Path,
) -> None:
    """Compatibility parser scripts must still work when invoked by file path."""
    inputs = {
        "wechat": tmp_path / "wechat.txt",
        "notes": tmp_path / "notes.md",
        "bookmarks": tmp_path / "bookmarks.json",
    }
    outputs = {
        "wechat": tmp_path / "wechat.json",
        "notes": tmp_path / "notes.json",
        "bookmarks": tmp_path / "bookmarks_out.json",
    }
    inputs["wechat"].write_text(
        "2026-04-20 14:30:22 老王: 学习Rust https://example.com\n",
        encoding="utf-8",
    )
    inputs["notes"].write_text("# Rust\n## Ownership\n- move semantics\n", encoding="utf-8")
    inputs["bookmarks"].write_text(
        '[{"title":"Example","url":"https://example.com","tags":["demo"],'
        '"folder":"Dev","date_added":"2026-01-01"}]',
        encoding="utf-8",
    )

    commands = [
        ["scripts/personal_ingest/parse_wechat.py", inputs["wechat"], outputs["wechat"]],
        ["scripts/personal_ingest/parse_notes.py", inputs["notes"], outputs["notes"]],
        [
            "scripts/personal_ingest/parse_bookmarks.py",
            inputs["bookmarks"],
            outputs["bookmarks"],
        ],
    ]

    for script, input_path, output_path in commands:
        result = subprocess.run(
            [sys.executable, script, str(input_path), str(output_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        data = json.loads(output_path.read_text(encoding="utf-8"))
        assert data.get("facts"), script


def test_generated_runtime_artifacts_are_gitignored() -> None:
    """Runtime trackers and planner outputs must not appear as untracked review noise."""
    artifacts = [
        "data/personal_ingest/sync_tracker.json",
        "data/planning_results/last_result.json",
    ]

    missed = []
    for artifact in artifacts:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", artifact],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            missed.append(artifact)

    assert not missed, "Generated runtime artifacts must be ignored: " + ", ".join(missed)


def test_root_does_not_contain_pip_install_transcript_artifacts() -> None:
    """Root should not contain accidental shell redirection files from package installs."""
    transcript_artifacts = [
        path
        for path in ROOT.iterdir()
        if path.is_file()
        and path.name.startswith("=")
        and "Collecting " in path.read_text(encoding="utf-8", errors="ignore")
    ]

    assert not transcript_artifacts, (
        "Remove accidental pip transcript artifacts from the repository root: "
        + ", ".join(path.name for path in transcript_artifacts)
    )


def test_unregistered_experimental_script_packages_are_gitignored() -> None:
    """Regenerated experiments need a governance decision before entering source control."""
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "scripts/dgenesis/test_bridge.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0


def test_autonomous_planner_does_not_reference_unregistered_dgenesis_package() -> None:
    """Root cleanup must not leave script entrypoints pointing at removed experiments."""
    import importlib

    planner = importlib.import_module("scripts.autonomous_planner")

    assert "evolve" not in planner.DEFAULT_PIPELINE_STEPS
    assert "evolve" not in planner.FULL_PIPELINE_STEPS
    assert planner.STEPS["evolve"].get("enabled") is False


def test_scripts_dgenesis_has_no_tracked_files() -> None:
    """`scripts/dgenesis/` is ignored experimental scratch — workflows/dgenesis/ is canonical.

    Stale tracked shadows under scripts/dgenesis/ would silently diverge from the
    canonical workflows/dgenesis/ recipe and let consumers import from a path the
    repository explicitly disowned via .gitignore.
    """
    result = subprocess.run(
        ["git", "ls-files", "scripts/dgenesis/"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    tracked = [line for line in result.stdout.splitlines() if line.strip()]
    assert tracked == [], (
        "scripts/dgenesis/ is gitignored but the following files are still tracked; "
        "remove them with `git rm` and rely on workflows/dgenesis/: " + ", ".join(tracked)
    )


def test_no_source_imports_from_scripts_dgenesis() -> None:
    """Production/test code must import the canonical workflows.dgenesis package only."""
    result = subprocess.run(
        [
            "git",
            "grep",
            "-l",
            "-E",
            r"from\s+scripts\.dgenesis|import\s+scripts\.dgenesis",
            "--",
            "*.py",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    offenders = [line for line in result.stdout.splitlines() if line.strip()]
    # The hygiene test itself may reference the dotted path in string form for
    # documentation purposes, but no Python file should actually import it.
    real_offenders = [
        path for path in offenders if path != "tests/unit/test_script_artifact_hygiene.py"
    ]
    assert real_offenders == [], (
        "These files import from scripts.dgenesis instead of workflows.dgenesis: "
        + ", ".join(real_offenders)
    )


def test_scripts_devtools_helpers_use_no_hardcoded_absolute_paths() -> None:
    """Dev-tool scripts under scripts/devtools/ must stay portable.

    Any tracked Python helper hard-coding an absolute filesystem prefix (e.g.
    /Volumes/, /Users/, /home/) is a one-shot artifact that should be deleted
    rather than carried forward — it cannot run on contributor machines and
    silently rots when the original path disappears.
    """
    result = subprocess.run(
        ["git", "ls-files", "scripts/devtools/*.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    forbidden_prefixes = ("/Volumes/", "/Users/", "/home/", "/private/var/folders/")
    offenders: list[str] = []
    for line in result.stdout.splitlines():
        rel = line.strip()
        if not rel:
            continue
        text = (ROOT / rel).read_text(encoding="utf-8", errors="ignore")
        for prefix in forbidden_prefixes:
            if f'"{prefix}' in text or f"'{prefix}" in text or f"# {prefix}" in text:
                offenders.append(f"{rel}: contains hard-coded {prefix}…")
                break

    assert offenders == [], (
        "Remove these one-shot dev-tool scripts (or rewrite them to use relative "
        "paths derived from __file__): " + "; ".join(offenders)
    )


def test_workflow_recipe_directories_with_python_modules_have_packages() -> None:
    """Every tracked workflows/<recipe>/ folder containing a tracked .py module
    must also track an __init__.py so the canonical recipe is importable as a
    proper package (e.g. `workflows.dashboard.monitor`). Bare module files
    without an __init__.py only work when invoked by path and silently break
    `python -m`, uvicorn `module:app` lookup, and downstream facade imports.
    """
    result = subprocess.run(
        ["git", "ls-files", "workflows/"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    tracked = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    py_modules: dict[str, list[str]] = {}
    package_markers: set[str] = set()
    for rel in tracked:
        parts = rel.split("/")
        if len(parts) < 3 or parts[0] != "workflows":
            continue
        directory = "/".join(parts[:-1])
        filename = parts[-1]
        if filename == "__init__.py":
            package_markers.add(directory)
        elif filename.endswith(".py"):
            py_modules.setdefault(directory, []).append(filename)

    missing = sorted(
        f"{directory}/ (modules: {', '.join(sorted(files))})"
        for directory, files in py_modules.items()
        if directory not in package_markers
    )
    assert missing == [], (
        "Add an __init__.py with B-OS frontmatter to make each canonical "
        "workflows/ recipe importable as a package: " + "; ".join(missing)
    )


def test_workflows_root_has_navigator_agents_md() -> None:
    """`workflows/` is now the canonical recipe layer (perception, reflection,
    dgenesis, scenario2/3, personal_ingest, dashboard, first_principles) and
    holds 40+ tracked .py modules — every other top-level dir of comparable
    weight (bin/, conductor/, demos/, docs/, monitoring/, nucleus/, organs/,
    tests/) ships an AGENTS.md routing file. Without one, the root AGENTS.md
    rule "修改前先读目标目录下的 AGENTS.md" has nothing to read for the most
    actively migrated layer in the repo, and contributors have no map of what
    each recipe is, how to invoke it, or which scripts/ facade points at it.
    """
    agents_md = ROOT / "workflows" / "AGENTS.md"
    assert agents_md.exists(), (
        "workflows/AGENTS.md is missing — add a DomainNavigator AGENTS.md "
        "that lists every recipe (perception/, reflection/, dgenesis/, "
        "scenario2/, scenario3/, personal_ingest/, dashboard/, "
        "first_principles/) and its scripts/ compat facade."
    )

    text = agents_md.read_text(encoding="utf-8")

    # YAML frontmatter that matches sibling DomainNavigator pattern.
    assert text.startswith("---\n"), (
        "workflows/AGENTS.md must open with a YAML frontmatter block "
        "matching bin/AGENTS.md, conductor/AGENTS.md, etc."
    )
    for required_field in ("Type: DomainNavigator", "Domain: workflows", "Status: ACTIVE"):
        assert required_field in text, (
            f"workflows/AGENTS.md frontmatter missing `{required_field}`."
        )

    # The navigator must enumerate every tracked recipe so it functions as a
    # real route table rather than a placeholder.
    required_recipe_routes = (
        "perception",
        "reflection",
        "dgenesis",
        "scenario2",
        "scenario3",
        "personal_ingest",
        "dashboard",
        "first_principles",
    )
    missing_routes = [name for name in required_recipe_routes if name not in text]
    assert missing_routes == [], (
        "workflows/AGENTS.md must mention every tracked recipe in its routing "
        "table; missing: " + ", ".join(missing_routes)
    )


def test_scripts_root_has_navigator_agents_md() -> None:
    """`scripts/` is the legacy facade + one-shot CLI / ops layer (70+ tracked
    .py files plus shell scripts) and is the most-touched dir whenever
    contributors hunt for "where do I put a quick verification script?".
    Without an AGENTS.md it has no routing map describing which subdirs are
    workflows/ facades (perception/reflection/scenario2/scenario3/
    personal_ingest), which are ops utilities (devtools/, rollback/), and
    which top-level scripts are still load-bearing entrypoints
    (autonomous_planner.py, bootstrap.py, ci-architecture-check.sh) versus
    one-shot data-injection legacies (inject_*, verify_*, update_*).

    Pairing scripts/AGENTS.md with the existing workflows/AGENTS.md closes
    the canonical-vs-facade routing loop so contributors can't accidentally
    grow new business logic under scripts/ instead of workflows/.
    """
    agents_md = ROOT / "scripts" / "AGENTS.md"
    assert agents_md.exists(), (
        "scripts/AGENTS.md is missing — add a DomainNavigator AGENTS.md that "
        "names the canonical-on-workflows rule, lists every facade subdir, "
        "and routes top-level scripts by purpose."
    )

    text = agents_md.read_text(encoding="utf-8")

    assert text.startswith("---\n"), (
        "scripts/AGENTS.md must open with a YAML frontmatter block matching "
        "bin/AGENTS.md, workflows/AGENTS.md, etc."
    )
    for required_field in ("Type: DomainNavigator", "Domain: scripts", "Status: ACTIVE"):
        assert required_field in text, (
            f"scripts/AGENTS.md frontmatter missing `{required_field}`."
        )

    # Every facade subdir that delegates to workflows/ must be on the route map.
    required_facade_routes = (
        "perception",
        "reflection",
        "scenario2",
        "scenario3",
        "personal_ingest",
        "devtools",
        "rollback",
    )
    missing_routes = [name for name in required_facade_routes if name not in text]
    assert missing_routes == [], (
        "scripts/AGENTS.md must mention every tracked subdir in its routing "
        "table; missing: " + ", ".join(missing_routes)
    )

    # The navigator must explicitly reinforce the canonical-on-workflows rule
    # so contributors can't read it and still grow new recipe code under
    # scripts/.
    assert "workflows" in text, (
        "scripts/AGENTS.md must reference workflows/ as the canonical recipe "
        "layer that scripts/ delegates to."
    )


def test_every_top_level_python_dir_has_navigator_agents_md() -> None:
    """Every top-level directory containing tracked Python source must ship an
    AGENTS.md so the root rule "修改前先读目标目录下的 AGENTS.md" actually has
    something to read for that layer. Schema/style choices (YAML
    frontmatter vs HTML banner) are deferred to each dir's own convention;
    this test only locks the *existence* invariant so newly added top-level
    layers can't grow .py modules without publishing a navigator.
    """
    dirs_with_python = _tracked_top_level_python_dirs()

    missing = [
        top
        for top in sorted(dirs_with_python)
        if not (ROOT / top / "AGENTS.md").exists()
    ]

    assert missing == [], (
        "Top-level directories containing tracked .py modules must each ship "
        "an AGENTS.md navigator: " + ", ".join(missing)
    )


def test_top_level_navigator_agents_md_use_domainnavigator_schema() -> None:
    """Every top-level subdirectory AGENTS.md must use the DomainNavigator
    schema: YAML frontmatter declaring ``Type: DomainNavigator`` and a
    ``Domain:`` field matching the directory name. This locks navigator
    style consistency across layers so the root rule "修改前先读目标
    目录下的 AGENTS.md" yields a uniform reading contract.

    The root AGENTS.md is excluded (it uses ``Type: RootNavigator``).
    """
    dirs_with_python = _tracked_top_level_python_dirs()

    violations: list[str] = []
    for top in sorted(dirs_with_python):
        nav = ROOT / top / "AGENTS.md"
        if not nav.exists():
            continue  # existence is enforced by the prior test
        text = nav.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            violations.append(f"{top}/AGENTS.md: missing YAML frontmatter (must start with '---')")
            continue
        end = text.find("\n---\n", 4)
        if end == -1:
            violations.append(f"{top}/AGENTS.md: unterminated YAML frontmatter")
            continue
        front = text[4:end]
        type_ok = any(
            line.strip() == "Type: DomainNavigator"
            for line in front.splitlines()
        )
        domain_ok = any(
            line.strip() == f"Domain: {top}"
            for line in front.splitlines()
        )
        if not type_ok:
            violations.append(f"{top}/AGENTS.md: frontmatter must declare 'Type: DomainNavigator'")
        if not domain_ok:
            violations.append(f"{top}/AGENTS.md: frontmatter must declare 'Domain: {top}'")

    assert violations == [], "DomainNavigator schema violations:\n  " + "\n  ".join(violations)


def test_top_level_navigator_agents_md_declare_status_and_updated_date() -> None:
    """Every top-level subdirectory AGENTS.md must declare a non-empty
    ``Status:`` field and an ``Updated:`` field whose value parses as a
    valid ``YYYY-MM-DD`` date. This is a ratchet: today every navigator
    already satisfies it, and locking the invariant prevents future
    drift toward stale or unstamped navigators.
    """
    import datetime as _dt

    dirs_with_python = _tracked_top_level_python_dirs()

    violations: list[str] = []
    for top in sorted(dirs_with_python):
        nav = ROOT / top / "AGENTS.md"
        if not nav.exists():
            continue
        text = nav.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            continue  # frontmatter shape is enforced by a sibling test
        end = text.find("\n---\n", 4)
        if end == -1:
            continue
        front_lines = text[4:end].splitlines()

        status_value: str | None = None
        updated_value: str | None = None
        for raw in front_lines:
            stripped = raw.strip()
            if stripped.startswith("Status:"):
                status_value = stripped[len("Status:") :].strip()
            elif stripped.startswith("Updated:"):
                updated_value = stripped[len("Updated:") :].strip()

        if not status_value:
            violations.append(f"{top}/AGENTS.md: frontmatter must declare a non-empty 'Status:' field")
        if not updated_value:
            violations.append(f"{top}/AGENTS.md: frontmatter must declare a non-empty 'Updated:' field")
            continue
        try:
            _dt.date.fromisoformat(updated_value)
        except ValueError:
            violations.append(
                f"{top}/AGENTS.md: 'Updated: {updated_value}' is not a valid YYYY-MM-DD date"
            )

    assert violations == [], (
        "Top-level navigator Status/Updated invariant violations:\n  "
        + "\n  ".join(violations)
    )


def test_organ_and_nucleus_subdir_have_agents_md_navigator() -> None:
    """Every ``organs/D[-_]<Name>/`` and ``nucleus/Z[-_]<Name>/`` subdirectory
    that contains tracked Python source must ship an AGENTS.md navigator.
    This extends the top-level navigator existence rule one layer deeper,
    so each domain organ and each nucleus sub-layer has a per-directory
    reading contract.

    Symlink-aliased duplicates (e.g. ``organs/D-Voice`` symlinking to
    ``organs/D_Voice``) are deduplicated by realpath, so a single
    AGENTS.md beneath the canonical directory satisfies both names.
    """
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    organ_subdirs: set[str] = set()
    nucleus_subdirs: set[str] = set()
    for line in result.stdout.splitlines():
        rel = line.strip()
        if not rel.endswith(".py"):
            continue
        parts = rel.split("/")
        if len(parts) < 3:
            continue
        if parts[0] == "organs" and (
            parts[1].startswith("D-") or parts[1].startswith("D_")
        ):
            organ_subdirs.add(f"organs/{parts[1]}")
        elif parts[0] == "nucleus" and (
            parts[1].startswith("Z-") or parts[1].startswith("Z_")
        ):
            nucleus_subdirs.add(f"nucleus/{parts[1]}")

    candidates = sorted(organ_subdirs | nucleus_subdirs)
    seen_real: set[str] = set()
    missing: list[str] = []
    for rel in candidates:
        path = ROOT / rel
        try:
            real = str(path.resolve())
        except OSError:
            real = str(path)
        if real in seen_real:
            continue  # symlink alias of an already-checked canonical dir
        seen_real.add(real)
        if not (path / "AGENTS.md").exists():
            missing.append(rel)

    assert missing == [], (
        "Each organ / nucleus subdirectory with tracked .py modules must ship "
        "an AGENTS.md navigator: " + ", ".join(missing)
    )


def test_nested_navigator_agents_md_use_modulenavigator_schema() -> None:
    """Every ``organs/D[-_]<Name>/AGENTS.md`` and ``nucleus/Z[-_]<Name>/AGENTS.md``
    must declare a YAML frontmatter block with ``Type: ModuleNavigator``,
    a non-empty ``Module:`` field, a non-empty ``Status:`` field, and an
    ``Updated:`` field that is a valid ISO ``YYYY-MM-DD`` date.

    This mirrors the top-level DomainNavigator schema/lifecycle invariants
    one layer deeper, so per-organ and per-nucleus-layer navigators stay
    structurally homogeneous and machine-checkable.
    """
    import datetime as _dt

    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    candidate_dirs: set[str] = set()
    for line in result.stdout.splitlines():
        rel = line.strip()
        if not rel.endswith(".py"):
            continue
        parts = rel.split("/")
        if len(parts) < 3:
            continue
        if parts[0] == "organs" and (
            parts[1].startswith("D-") or parts[1].startswith("D_")
        ):
            candidate_dirs.add(f"organs/{parts[1]}")
        elif parts[0] == "nucleus" and (
            parts[1].startswith("Z-") or parts[1].startswith("Z_")
        ):
            candidate_dirs.add(f"nucleus/{parts[1]}")

    seen_real: set[str] = set()
    violations: list[str] = []
    for rel in sorted(candidate_dirs):
        path = ROOT / rel
        try:
            real = str(path.resolve())
        except OSError:
            real = str(path)
        if real in seen_real:
            continue
        seen_real.add(real)
        agents_md = path / "AGENTS.md"
        if not agents_md.exists():
            continue  # existence covered by separate test

        text = agents_md.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            violations.append(f"{rel}/AGENTS.md: missing YAML frontmatter (must start with '---')")
            continue
        try:
            end = text.index("\n---\n", 4)
        except ValueError:
            violations.append(f"{rel}/AGENTS.md: unterminated YAML frontmatter block")
            continue
        block = text[4:end]
        fields: dict[str, str] = {}
        for raw in block.splitlines():
            if ":" in raw:
                k, _, v = raw.partition(":")
                fields[k.strip()] = v.strip()

        type_value = fields.get("Type", "")
        module_value = fields.get("Module", "")
        status_value = fields.get("Status", "")
        updated_value = fields.get("Updated", "")

        if type_value != "ModuleNavigator":
            violations.append(
                f"{rel}/AGENTS.md: 'Type:' must be 'ModuleNavigator', got '{type_value}'"
            )
        if not module_value:
            violations.append(f"{rel}/AGENTS.md: frontmatter must declare a non-empty 'Module:' field")
        if not status_value:
            violations.append(f"{rel}/AGENTS.md: frontmatter must declare a non-empty 'Status:' field")
        if not updated_value:
            violations.append(f"{rel}/AGENTS.md: frontmatter must declare a non-empty 'Updated:' field")
        else:
            try:
                _dt.date.fromisoformat(updated_value)
            except ValueError:
                violations.append(
                    f"{rel}/AGENTS.md: 'Updated: {updated_value}' is not a valid YYYY-MM-DD date"
                )

    assert violations == [], (
        "Nested ModuleNavigator schema invariant violations:\n  "
        + "\n  ".join(violations)
    )


def test_all_navigator_agents_md_pass_context_compiler() -> None:
    """Every navigator ``AGENTS.md`` shipped under top-level Python dirs,
    ``organs/D[-_]<Name>/`` and ``nucleus/Z[-_]<Name>/`` must validate
    cleanly via ``context_compiler.validate_agents_file`` (zero errors).

    This is a CI-gate ratchet: drift in required sections, frontmatter
    keys, or path references in any navigator immediately breaks tests
    instead of waiting for the manual ``--validate`` CLI step.

    Symlink-aliased duplicates (e.g. ``organs/D-Voice`` vs ``D_Voice``)
    are deduplicated by realpath.
    """
    context_compiler = load_module_from_path(
        "tests_context_compiler",
        ROOT / "organs" / "D-Logos" / "organs" / "context_compiler.py",
    )

    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    nav_dirs: set[str] = set()
    for line in result.stdout.splitlines():
        rel = line.strip()
        if not rel.endswith(".py"):
            continue
        parts = rel.split("/")
        if not parts:
            continue
        # Top-level navigator (organs/, nucleus/, monitoring/, etc.)
        if len(parts) >= 2:
            nav_dirs.add(parts[0])
        # Nested organ / nucleus subdirs
        if len(parts) >= 3:
            if parts[0] == "organs" and (
                parts[1].startswith("D-") or parts[1].startswith("D_")
            ):
                nav_dirs.add(f"organs/{parts[1]}")
            elif parts[0] == "nucleus" and (
                parts[1].startswith("Z-") or parts[1].startswith("Z_")
            ):
                nav_dirs.add(f"nucleus/{parts[1]}")

    seen_real: set[str] = set()
    failures: list[str] = []
    for rel in sorted(nav_dirs):
        path = ROOT / rel
        try:
            real = str(path.resolve())
        except OSError:
            real = str(path)
        if real in seen_real:
            continue
        seen_real.add(real)
        agents_md = path / "AGENTS.md"
        if not agents_md.exists():
            continue  # existence ratchets cover this elsewhere

        validation = context_compiler.validate_agents_file(agents_md)
        if not validation.is_valid:
            errors = "; ".join(
                f"{i.severity}: {i.message}"
                for i in validation.issues
                if i.severity == "error"
            )
            failures.append(f"{rel}/AGENTS.md → {errors}")

    assert failures == [], (
        "context_compiler validation failures:\n  " + "\n  ".join(failures)
    )


def test_formal_and_property_test_suites_collect_cleanly() -> None:
    """``tests/formal/`` and ``tests/property/`` must remain collectable
    by pytest so that legacy DBT-03 (missing ``hypothesis`` dependency)
    and DBT-04 (broken formal task-store invariants) cannot silently
    regress.

    A collection-only run is sufficient — we only need the import graph
    to resolve and pytest to enumerate tests without errors. Execution
    of the underlying invariants is covered by the regular suites.
    """
    for suite in ("tests/formal", "tests/property"):
        suite_path = ROOT / suite
        if not suite_path.exists():
            continue
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                suite,
                "--collect-only",
                "-q",
                "--override-ini=addopts=",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, (
            f"{suite} fails pytest collection (regression of DBT-03/DBT-04):\n"
            f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
        )
