from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Cockpit Manifest Consumer ≡ Module
# 内涵 ≝ {Governance, Cockpit, Manifest, Consumer}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, GovernanceCockpitManifestConsumer)}
# 功能 ⊢ {Governance_Cockpit, Cockpit_Manifest, Manifest_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: docs/plans/2026-03-26-governance-cockpit-demo-site-design.md
Summary: Governance cockpit manifest consumer demo — reads bundle manifest.json and prints a compact site overview.
---

Demo: Governance Cockpit Manifest Consumer
Shows: How an upper-layer consumer can read cockpit bundle manifest.json without parsing HTML
Requires: A generated cockpit demo bundle with manifest.json
Run: python3 docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py /path/to/manifest.json
"""

import json
import sys
from pathlib import Path


def load_manifest(manifest_path: Path) -> dict:
    """Load a cockpit bundle manifest from disk."""
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _filter_manifest_tasks(payload: dict, task_id: str | None = None) -> dict:
    """Return a manifest payload filtered to a single task when requested."""
    if not task_id:
        return payload
    filtered = dict(payload)
    filtered["tasks"] = [
        task for task in list(payload.get("tasks") or [])
        if str(task.get("task_id", "")).strip() == task_id
    ]
    return filtered


def _local_possession_label(task: dict) -> str:
    """Render a compact local possession label for human-facing views."""
    payload = dict(task.get("local_possession") or {})
    role_id = str(payload.get("role_id", "")).strip()
    scope = str(payload.get("governance_scope", "")).strip()
    owner = str(payload.get("owner_id", "")).strip()
    if not any([role_id, scope, owner]):
        return ""
    parts = [role_id or "—"]
    if scope:
        parts.append(f"scope={scope}")
    if owner:
        parts.append(f"owner={owner}")
    return " | ".join(parts)


def render_manifest_html_summary(manifest_path: Path, task_id: str | None = None) -> str:
    """Render a tiny HTML summary directly from a cockpit bundle manifest."""
    payload = _filter_manifest_tasks(load_manifest(manifest_path), task_id=task_id)
    site = dict(payload.get("site") or {})
    summary = dict(payload.get("summary") or {})
    tasks = list(payload.get("tasks") or [])
    task_cards = "\n".join(
        [
            "\n".join(
                [
                    f'      <article class="task-card {str(task.get("severity", "neutral")).strip()}">',
                    f'        <h2>{str(task.get("task_id", "—")).strip()}</h2>',
                    f'        <p><strong>Hero</strong>: {str(task.get("hero", "—")).strip()}</p>',
                    f'        <p><strong>Concern</strong>: {str(task.get("concern", "stable")).strip()}</p>',
                    f'        <p><strong>Page</strong>: {str(task.get("page_name", "—")).strip()}</p>',
                    (
                        f'        <p><strong>Local Possession</strong>: {_local_possession_label(task)}</p>'
                        if _local_possession_label(task)
                        else ""
                    ),
                    (
                        "        <p><strong>Local Command</strong>: "
                        + str(dict(task.get("local_command") or {}).get("command", "—")).strip()
                        + "</p>"
                        if str(dict(task.get("local_command") or {}).get("command", "")).strip()
                        else ""
                    ),
                    "      </article>",
                ]
            )
            for task in tasks
        ]
    )
    return "\n".join(
        [
            "<!doctype html>",
            '<html lang="zh-CN">',
            "<head>",
            '  <meta charset="utf-8" />',
            '  <meta name="viewport" content="width=device-width, initial-scale=1" />',
            "  <title>Governance Cockpit Manifest Summary</title>",
            "  <style>",
            "    body { margin: 0; padding: 32px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f7fb; color: #172033; }",
            "    .page { max-width: 860px; margin: 0 auto; display: grid; gap: 20px; }",
            "    .hero, .summary, .task-card { background: #ffffff; border-radius: 18px; padding: 20px; box-shadow: 0 12px 36px rgba(23, 32, 51, 0.08); }",
            "    .tasks { display: grid; gap: 14px; }",
            "    .task-card.warning { border-left: 8px solid #d97706; }",
            "    .task-card.success { border-left: 8px solid #16a34a; }",
            "    .task-card.danger { border-left: 8px solid #dc2626; }",
            "  </style>",
            "</head>",
            "<body>",
            '  <main class="page">',
            '    <section class="hero">',
            f'      <h1>{str(site.get("title", "Governance Cockpit")).strip()}</h1>',
            f'      <p>{str(site.get("kind", "unknown")).strip()} | generated {str(site.get("generated_at", "—")).strip()}</p>',
            "    </section>",
            '    <section class="summary">',
            "      <h2>Summary</h2>",
            f'      <p>Total={summary.get("total_tasks", 0)} | Critical={summary.get("critical", 0)} | Attention={summary.get("attention", 0)} | Contained={summary.get("contained", 0)} | Stable={summary.get("stable", 0)}</p>',
            "    </section>",
            '    <section class="tasks">',
            task_cards,
            "    </section>",
            "  </main>",
            "</body>",
            "</html>",
        ]
    )


def render_manifest_overview(manifest_path: Path, task_id: str | None = None) -> list[str]:
    """Render a compact, human-readable overview from a cockpit bundle manifest."""
    payload = _filter_manifest_tasks(load_manifest(manifest_path), task_id=task_id)
    site = dict(payload.get("site") or {})
    summary = dict(payload.get("summary") or {})
    pages = dict(payload.get("pages") or {})
    tasks = list(payload.get("tasks") or [])

    lines = [
        "Governance Cockpit Demo Consumer",
        "Site: "
        + str(site.get("title", "—")).strip()
        + " ("
        + str(site.get("kind", "unknown")).strip()
        + ")",
        "Generated: " + str(site.get("generated_at", "—")).strip(),
        "Primary Task: " + str(site.get("primary_task_id", "—")).strip(),
        "Summary: total="
        + str(summary.get("total_tasks", 0))
        + " | critical="
        + str(summary.get("critical", 0))
        + " | attention="
        + str(summary.get("attention", 0))
        + " | contained="
        + str(summary.get("contained", 0))
        + " | stable="
        + str(summary.get("stable", 0)),
        "Pages: index="
        + str(pages.get("index", "—")).strip()
        + " | primary="
        + str(pages.get("primary", "—")).strip(),
        "Tasks:",
    ]
    for task in tasks:
        lines.append(
            "- "
            + str(task.get("task_id", "—")).strip()
            + " ["
            + str(task.get("severity", "neutral")).strip()
            + "/"
            + str(task.get("risk", "low")).strip()
            + "] "
            + str(task.get("concern", "stable")).strip()
            + " -> "
            + str(task.get("page_name", "—")).strip()
            + " | hero="
            + str(task.get("hero", "—")).strip()
        )
        local_label = _local_possession_label(task)
        local_command = str(dict(task.get("local_command") or {}).get("command", "")).strip()
        if local_label or local_command:
            lines.append(
                "  local="
                + (local_label or "—")
                + " | next="
                + (local_command or "—")
            )
    return lines


def main(argv: list[str] | None = None) -> int:
    """Run the manifest consumer demo."""
    args = list(argv if argv is not None else sys.argv[1:])
    as_json = False
    as_html_summary = False
    task_id: str | None = None
    output_path: str = ""
    if args and args[0] == "--json":
        as_json = True
        args = args[1:]
    if args and args[0] == "--html-summary":
        as_html_summary = True
        args = args[1:]
    if len(args) >= 2 and args[0] == "--task-id":
        task_id = str(args[1]).strip()
        args = args[2:]
    if len(args) >= 2 and args[0] == "--output":
        output_path = str(args[1]).strip()
        args = args[2:]

    if not args:
        print(
            "Usage: python3 docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py "
            "[--json] [--html-summary] [--task-id <task-id>] [--output <file>] "
            "/path/to/manifest.json"
        )
        return 1

    manifest_path = Path(args[0]).expanduser().resolve()
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}")
        return 1

    if as_json:
        print(
            json.dumps(
                _filter_manifest_tasks(load_manifest(manifest_path), task_id=task_id),
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    if as_html_summary:
        html = render_manifest_html_summary(manifest_path, task_id=task_id)
        if output_path:
            Path(output_path).expanduser().resolve().write_text(html, encoding="utf-8")
            print(f"HTML summary written to {output_path}")
            return 0
        print(html)
        return 0

    for line in render_manifest_overview(manifest_path, task_id=task_id):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
