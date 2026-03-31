"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos genesis — CLI surface for Genesis system management."
Tags:
  - cli
  - genesis
  - archetype
  - ego
  - spore
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# B-OS Genesis CLI Surface
#
# Exposes Genesis system management via CLI:
# - Archetype management (list/distill)
# - Ego engine operations (spark/sense)
# - Spore distillation
# - Queen system operations (describe/spawn)
# - Hive template listing
# - First application role MVP operations (digital twin / digital steward / work assistant / family health assistant / reserved historian)
# - Family member sub-hive operations
# - Family hub operations
# - Personal hive operations
# - Personal/family linkage view
#
# Most operations require daemon authentication and use bos_call().
# Queen template operations are local and use the in-memory template library.
# =============================================================================
import argparse
import json
import sys

from nucleus.Z_Spore.interfaces.template_contracts import assemble_node_from_templates
from organs.D_Genesis.organs.queen_system import QueenSystem

from .api_client import DaemonConnectionError, bos_call

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: object

try:
    from .ui import console as rich_console
    from .ui import print_error, print_info, print_success

    console = rich_console
    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)
    _RICH = False

    def print_error(msg: str) -> None:
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:
        print(f"[INFO] {msg}")

    def print_success(msg: str) -> None:
        print(f"[SUCCESS] {msg}")


# ---------------------------------------------------------------------------
# Command handlers - Archetype
# ---------------------------------------------------------------------------


def handle_genesis_archetype_list(args: argparse.Namespace) -> None:
    """List available archetypes.

    显示所有可用的原型列表。
    """
    try:
        result = bos_call("bos://genesis/archetype/list", {})
        if result.get("status") == "success":
            data = result.get("data", [])

            if _RICH:
                console.rule("[bold cyan]Available Archetypes")
            else:
                print("\n=== Available Archetypes ===")

            if not data:
                print_info("No archetypes found.")
                return

            for archetype in data:
                name = archetype.get("name", "unknown")
                description = archetype.get("description", "")
                print(f"  • {name}: {description}")
        else:
            print_error(f"Failed to list archetypes: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_genesis_archetype_distill(args: argparse.Namespace) -> None:
    """Distill a new archetype.

    从现有经验中蒸馏出新的原型。
    """
    source = getattr(args, "source", None)
    name = getattr(args, "name", None)

    if not source:
        print_error("Source is required for distillation")
        print_info("Usage: bos genesis archetype distill --source <source> --name <name>")
        sys.exit(1)

    if not name:
        print_error("Name is required for distillation")
        print_info("Usage: bos genesis archetype distill --source <source> --name <name>")
        sys.exit(1)

    try:
        payload = {"source": source, "name": name}
        result = bos_call("bos://genesis/archetype/distill", payload)

        if result.get("status") == "success":
            print_success(f"Archetype distilled successfully: {name}")
            data = result.get("data", {})
            if data.get("path"):
                print_info(f"Archetype saved to: {data['path']}")
        else:
            print_error(f"Failed to distill archetype: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Ego
# ---------------------------------------------------------------------------


def handle_genesis_ego_spark(args: argparse.Namespace) -> None:
    """Spark the Ego engine.

    激活Ego引擎，启动认知过程。
    """
    try:
        context = getattr(args, "context", None)
        payload = {}
        if context:
            payload["context"] = context

        result = bos_call("bos://genesis/ego/spark", payload)

        if result.get("status") == "success":
            print_success("Ego engine sparked successfully")
            data = result.get("data", {})
            session_id = data.get("session_id")
            if session_id:
                print_info(f"Session ID: {session_id}")
        else:
            print_error(f"Failed to spark Ego: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_genesis_ego_sense(args: argparse.Namespace) -> None:
    """Sense through the Ego engine.

    通过Ego引擎进行感知和认知处理。
    """
    input_data = getattr(args, "input", None)

    if not input_data:
        print_error("Input is required for sense operation")
        print_info("Usage: bos genesis ego sense --input <input>")
        sys.exit(1)

    try:
        payload = {"input": input_data}
        result = bos_call("bos://genesis/ego/sense", payload)

        if result.get("status") == "success":
            print_success("Ego sense completed")
            data = result.get("data", {})
            perception = data.get("perception")
            if perception:
                print(f"  Perception: {perception}")
        else:
            print_error(f"Failed to sense through Ego: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Spore
# ---------------------------------------------------------------------------


def handle_genesis_spore_distill(args: argparse.Namespace) -> None:
    """Distill a Spore.

    蒸馏Spore，提取核心知识和模式。
    """
    source = getattr(args, "source", None)

    if not source:
        print_error("Source is required for spore distillation")
        print_info("Usage: bos genesis spore distill --source <source>")
        sys.exit(1)

    try:
        payload = {"source": source}
        result = bos_call("bos://genesis/spore/distill", payload)

        if result.get("status") == "success":
            print_success("Spore distilled successfully")
            data = result.get("data", {})
            spore_id = data.get("spore_id")
            if spore_id:
                print_info(f"Spore ID: {spore_id}")
            path = data.get("path")
            if path:
                print_info(f"Saved to: {path}")
        else:
            print_error(f"Failed to distill spore: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Queen
# ---------------------------------------------------------------------------


def _print_queen_json(payload: object) -> None:
    """Render a queen payload as stable JSON."""
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def handle_genesis_hive_list(args: argparse.Namespace) -> None:
    """List available hive templates."""
    queen = QueenSystem()
    templates = [template.to_dict() for template in queen.get_template_library().list_hives()]

    if getattr(args, "json", False):
        _print_queen_json(templates)
        return

    print_success("Available hive templates:")
    for template in templates:
        default_roles = ", ".join(template.get("default_role_templates", [])) or "—"
        shared_mounts = ", ".join(template.get("shared_memory_mounts", [])) or "—"
        print_info(
            f"- {template['template_id']} ({template['governance'].get('sovereignty_level', '—')}): {template.get('description', '') or '—'}"
        )
        print_info(f"  Default roles: {default_roles}")
        print_info(f"  Shared memory mounts: {shared_mounts}")


def handle_genesis_hive_overview(args: argparse.Namespace) -> None:
    """Render a grouped hive template overview."""
    queen = QueenSystem()
    templates = [template.to_dict() for template in queen.get_template_library().list_hives()]

    groups: dict[str, list[dict[str, object]]] = {}
    for template in templates:
        sovereignty = str(template.get("governance", {}).get("sovereignty_level", "unknown"))
        groups.setdefault(sovereignty, []).append(template)

    overview = {
        "summary": {
            "total_hives": len(templates),
            "sovereignty_groups": len(groups),
        },
        "groups": {
            sovereignty: {
                "count": len(items),
                "template_ids": [item["template_id"] for item in items],
                "default_role_templates": sorted(
                    {role for item in items for role in item.get("default_role_templates", [])}
                ),
            }
            for sovereignty, items in sorted(groups.items())
        },
    }

    if getattr(args, "json", False):
        _print_queen_json(overview)
        return

    print_success("Hive template overview:")
    print_info(
        f"Total hives: {overview['summary']['total_hives']} | "
        f"Sovereignty groups: {overview['summary']['sovereignty_groups']}"
    )
    for sovereignty, group in overview["groups"].items():
        print_info(
            f"- {sovereignty}: {group['count']} hive(s) → {', '.join(group['template_ids'])}"
        )
        print_info(
            "  Roles: " + ", ".join(group["default_role_templates"]) if group["default_role_templates"] else "  Roles: —"
        )


def handle_genesis_hive_linkage(args: argparse.Namespace) -> None:
    """Render the linkage view between the personal and family hive templates."""
    queen = QueenSystem()
    linkage = queen.describe_hive_linkage(
        getattr(args, "personal_hive_template_id", "") or "personal_hive_v1",
        getattr(args, "family_hive_template_id", "") or "family_hive_v1",
    )

    if getattr(args, "json", False):
        _print_queen_json(linkage)
        return

    summary = linkage["summary"]
    print_success("Personal ↔ Family hive linkage:")
    print_info(
        f"Personal hive: {summary['personal_hive_template_id']} | "
        f"Family hive: {summary['family_hive_template_id']}"
    )
    print_info(
        "Shared default roles: "
        + (", ".join(summary["shared_default_roles"]) if summary["shared_default_roles"] else "—")
    )
    print_info(
        "Shared memory mounts: "
        + (", ".join(summary["shared_memory_mounts"]) if summary["shared_memory_mounts"] else "—")
    )
    print_info("Bridge roles:")
    for item in linkage["linkage"]["bridge_roles"]:
        print_info(
            f"- [{item['side']}] {item['template_id']} ({item['control_plane']}) — {item['purpose']}"
        )
    print_info("Control path:")
    for item in linkage["linkage"]["control_path"]:
        print_info(
            f"- {item['from_role_template_id']} → {item['to_role_template_id']} ({item['purpose']})"
        )


def handle_genesis_role_list(args: argparse.Namespace) -> None:
    """List available role templates."""
    queen = QueenSystem()
    templates = [template.to_dict() for template in queen.get_template_library().list_roles()]

    if getattr(args, "json", False):
        _print_queen_json(templates)
        return

    print_success("Available role templates:")
    for template in templates:
        print_info(
            f"- {template['template_id']} ({template['role_id']}): {template.get('description', '') or '—'}"
        )
        print_info(
            f"  Prototype: {template.get('prototype_id', '') or '—'} | "
            f"Sovereignty: {template.get('governance', {}).get('sovereignty_level', '—')} | "
            f"Control plane: {template.get('governance', {}).get('control_plane', '—')}"
        )
        print_info(
            "  Skills: "
            + ", ".join(template.get("skill_bundle", []))
        )


def handle_genesis_queen_describe(args: argparse.Namespace) -> None:
    """Describe a hive template from the queen template library."""
    queen = QueenSystem()
    description = queen.describe_hive_template(args.hive_template_id)

    if getattr(args, "json", False):
        _print_queen_json(description)
        return

    print_success(f"Hive template: {description['template_id']}")
    print_info(f"Version: {description['version']}")
    print_info(f"Owner: {description.get('owner_id', '') or '—'}")
    print_info(f"Description: {description.get('description', '') or '—'}")
    print_info(
        "Default roles: "
        + ", ".join(description.get("default_role_templates", []))
    )
    print_info(
        "Shared memory mounts: "
        + ", ".join(description.get("shared_memory_mounts", []))
    )


def handle_genesis_queen_spawn_role(args: argparse.Namespace) -> None:
    """Spawn a single node from a role template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        args.role_template_id,
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or '—'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")


def handle_genesis_queen_spawn_hive(args: argparse.Namespace) -> None:
    """Spawn the default roles for a hive template."""
    queen = QueenSystem()
    results = queen.spawn_hive(
        args.hive_template_id,
        created_by=args.created_by,
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
    )

    payload = [result.to_dict() for result in results]
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned {len(payload)} node(s) from hive template {args.hive_template_id}"
    )
    for item in payload:
        print_info(
            f"- {item['node_id']} ← {item['role_template_id']} ({item['assembly']['sovereignty_level']})"
        )


# ---------------------------------------------------------------------------
# Command handlers - First application role MVPs
# ---------------------------------------------------------------------------


def _build_role_manifest(
    role_template_id: str,
    *,
    hive_template_id: str,
    preview_actor: str,
) -> dict[str, object]:
    """Build a preview manifest for a first-tier application role template."""
    queen = QueenSystem()
    library = queen.get_template_library()

    role_template = library.get_role(role_template_id)
    if role_template is None:
        raise KeyError(f"Role template '{role_template_id}' not found")

    prototype_template = library.get_prototype(role_template.prototype_id)
    if prototype_template is None:
        raise KeyError(f"Prototype template '{role_template.prototype_id}' not found")

    effective_hive_template_id = hive_template_id or "personal_hive_v1"
    hive_template = library.get_hive(effective_hive_template_id)
    if hive_template is None:
        raise KeyError(f"Hive template '{effective_hive_template_id}' not found")

    preview = assemble_node_from_templates(
        role_template,
        prototype_template=prototype_template,
        hive_template=hive_template,
        created_by=preview_actor,
    )

    return {
        "role_template": role_template.to_dict(),
        "prototype_template": prototype_template.to_dict(),
        "hive_template": hive_template.to_dict(),
        "assembly_preview": {
            "role_id": preview.role_id,
            "template_id": preview.template_id,
            "template_version": preview.template_version,
            "owner_id": preview.owner_id,
            "parent_node_id": preview.parent_node_id,
            "hive_id": preview.hive_id,
            "sovereignty_level": preview.sovereignty_level,
            "identity_profile": dict(preview.identity_profile),
            "persona_profile": dict(preview.persona_profile),
            "skill_bundle": list(preview.skill_bundle),
            "tool_bundle": list(preview.tool_bundle),
            "memory_mounts": list(preview.memory_mounts),
            "governance": dict(preview.governance),
        },
        "recommended_spawn": {
            "role_template_id": role_template.template_id,
            "role_id": role_template.role_id,
            "prototype_id": role_template.prototype_id,
            "hive_template_id": hive_template.template_id,
            "control_plane": str(role_template.governance.get("control_plane", "")),
            "sovereignty_level": str(preview.sovereignty_level),
            "spawn_policy": dict(role_template.spawn_policy),
            "mutation_policy": dict(role_template.mutation_policy),
        },
    }


def handle_genesis_twin_describe(args: argparse.Namespace) -> None:
    """Describe the first digital twin role template."""
    manifest = _build_role_manifest(
        "digital_twin_v1",
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        preview_actor="digital_twin_preview",
    )

    if getattr(args, "json", False):
        _print_queen_json(manifest)
        return

    role_template = manifest["role_template"]
    prototype_template = manifest["prototype_template"]
    hive_template = manifest["hive_template"]
    preview = manifest["assembly_preview"]
    recommended = manifest["recommended_spawn"]

    print_success(
        f"Digital twin template: {role_template['template_id']} → {role_template['role_id']}"
    )
    print_info(f"Prototype: {prototype_template['template_id']}")
    print_info(f"Hive template: {hive_template['template_id']}")
    print_info(f"Sovereignty: {preview['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {recommended['control_plane'] or '—'}")
    print_info(
        "Skills: " + ", ".join(preview.get("skill_bundle", []))
    )
    print_info(
        "Tools: " + ", ".join(preview.get("tool_bundle", []))
    )
    print_info(
        "Memory mounts: " + ", ".join(preview.get("memory_mounts", []))
    )
    print_info(
        "Spawn command: bos genesis twin spawn --created-by <actor> --json"
    )


def handle_genesis_twin_spawn(args: argparse.Namespace) -> None:
    """Spawn the first digital twin node from the default template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        "digital_twin_v1",
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "personal_hive_v1",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned digital twin node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or 'personal_hive_v1'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {payload['role_template']['governance'].get('control_plane', '—')}")


def handle_genesis_steward_describe(args: argparse.Namespace) -> None:
    """Describe the first digital steward role template."""
    manifest = _build_role_manifest(
        "digital_steward_v1",
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        preview_actor="digital_steward_preview",
    )

    if getattr(args, "json", False):
        _print_queen_json(manifest)
        return

    role_template = manifest["role_template"]
    prototype_template = manifest["prototype_template"]
    hive_template = manifest["hive_template"]
    preview = manifest["assembly_preview"]
    recommended = manifest["recommended_spawn"]

    print_success(
        f"Digital steward template: {role_template['template_id']} → {role_template['role_id']}"
    )
    print_info(f"Prototype: {prototype_template['template_id']}")
    print_info(f"Hive template: {hive_template['template_id']}")
    print_info(f"Sovereignty: {preview['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {recommended['control_plane'] or '—'}")
    print_info("Skills: " + ", ".join(preview.get("skill_bundle", [])))
    print_info("Tools: " + ", ".join(preview.get("tool_bundle", [])))
    print_info("Memory mounts: " + ", ".join(preview.get("memory_mounts", [])))
    print_info(
        "Spawn command: bos genesis steward spawn --created-by <actor> --json"
    )


def handle_genesis_steward_spawn(args: argparse.Namespace) -> None:
    """Spawn the first digital steward node from the default template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        "digital_steward_v1",
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "family_hive_v1",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned digital steward node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or 'family_hive_v1'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {payload['role_template']['governance'].get('control_plane', '—')}")


def handle_genesis_work_describe(args: argparse.Namespace) -> None:
    """Describe the first work assistant role template."""
    manifest = _build_role_manifest(
        "work_assistant_v1",
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        preview_actor="work_assistant_preview",
    )

    if getattr(args, "json", False):
        _print_queen_json(manifest)
        return

    role_template = manifest["role_template"]
    prototype_template = manifest["prototype_template"]
    hive_template = manifest["hive_template"]
    preview = manifest["assembly_preview"]
    recommended = manifest["recommended_spawn"]

    print_success(
        f"Work assistant template: {role_template['template_id']} → {role_template['role_id']}"
    )
    print_info(f"Prototype: {prototype_template['template_id']}")
    print_info(f"Hive template: {hive_template['template_id']}")
    print_info(f"Sovereignty: {preview['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {recommended['control_plane'] or '—'}")
    print_info("Skills: " + ", ".join(preview.get("skill_bundle", [])))
    print_info("Tools: " + ", ".join(preview.get("tool_bundle", [])))
    print_info("Memory mounts: " + ", ".join(preview.get("memory_mounts", [])))
    print_info("Spawn command: bos genesis work spawn --created-by <actor> --json")


def handle_genesis_work_spawn(args: argparse.Namespace) -> None:
    """Spawn the first work assistant node from the default template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        "work_assistant_v1",
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "work_hive_v1",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned work assistant node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or 'work_hive_v1'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {payload['role_template']['governance'].get('control_plane', '—')}")


def handle_genesis_health_describe(args: argparse.Namespace) -> None:
    """Describe the first family health assistant role template."""
    manifest = _build_role_manifest(
        "family_health_assistant_v1",
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        preview_actor="family_health_assistant_preview",
    )

    if getattr(args, "json", False):
        _print_queen_json(manifest)
        return

    role_template = manifest["role_template"]
    prototype_template = manifest["prototype_template"]
    hive_template = manifest["hive_template"]
    preview = manifest["assembly_preview"]
    recommended = manifest["recommended_spawn"]

    print_success(
        f"Family health assistant template: {role_template['template_id']} → {role_template['role_id']}"
    )
    print_info(f"Prototype: {prototype_template['template_id']}")
    print_info(f"Hive template: {hive_template['template_id']}")
    print_info(f"Sovereignty: {preview['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {recommended['control_plane'] or '—'}")
    print_info("Skills: " + ", ".join(preview.get("skill_bundle", [])))
    print_info("Tools: " + ", ".join(preview.get("tool_bundle", [])))
    print_info("Memory mounts: " + ", ".join(preview.get("memory_mounts", [])))
    print_info("Spawn command: bos genesis health spawn --created-by <actor> --json")


def handle_genesis_health_spawn(args: argparse.Namespace) -> None:
    """Spawn the first family health assistant node from the default template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        "family_health_assistant_v1",
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "family_hive_v1",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned family health assistant node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or 'family_hive_v1'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {payload['role_template']['governance'].get('control_plane', '—')}")


def handle_genesis_historian_describe(args: argparse.Namespace) -> None:
    """Describe the first reserved historian role template."""
    manifest = _build_role_manifest(
        "reserved_historian_v1",
        hive_template_id=getattr(args, "hive_template_id", "") or "",
        preview_actor="reserved_historian_preview",
    )

    if getattr(args, "json", False):
        _print_queen_json(manifest)
        return

    role_template = manifest["role_template"]
    prototype_template = manifest["prototype_template"]
    hive_template = manifest["hive_template"]
    preview = manifest["assembly_preview"]
    recommended = manifest["recommended_spawn"]

    print_success(
        f"Reserved historian template: {role_template['template_id']} → {role_template['role_id']}"
    )
    print_info(f"Prototype: {prototype_template['template_id']}")
    print_info(f"Hive template: {hive_template['template_id']}")
    print_info(f"Sovereignty: {preview['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {recommended['control_plane'] or '—'}")
    print_info("Skills: " + ", ".join(preview.get("skill_bundle", [])))
    print_info("Tools: " + ", ".join(preview.get("tool_bundle", [])))
    print_info("Memory mounts: " + ", ".join(preview.get("memory_mounts", [])))
    print_info("Spawn command: bos genesis historian spawn --created-by <actor> --json")


def handle_genesis_historian_spawn(args: argparse.Namespace) -> None:
    """Spawn the first reserved historian node from the default template."""
    queen = QueenSystem()
    result = queen.spawn_role(
        "reserved_historian_v1",
        created_by=args.created_by,
        hive_template_id=getattr(args, "hive_template_id", "") or "personal_hive_v1",
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
        node_id=getattr(args, "node_id", "") or "",
    )

    payload = result.to_dict()
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    print_success(
        f"Spawned reserved historian node {payload['node_id']} from {payload['role_template_id']}"
    )
    print_info(f"Hive template: {payload['hive_template_id'] or 'personal_hive_v1'}")
    print_info(f"Hive ID: {payload['assembly']['hive_id'] or '—'}")
    print_info(f"Sovereignty: {payload['assembly']['sovereignty_level'] or '—'}")
    print_info(f"Control plane: {payload['role_template']['governance'].get('control_plane', '—')}")


def handle_genesis_member_describe(args: argparse.Namespace) -> None:
    """Describe the first family member sub-hive template."""
    queen = QueenSystem()
    description = queen.describe_hive_template(
        getattr(args, "hive_template_id", "") or "member_hive_v1"
    )

    if getattr(args, "json", False):
        _print_queen_json(description)
        return

    print_success(f"Family member hive template: {description['template_id']}")
    print_info(f"Version: {description['version']}")
    print_info(f"Owner: {description.get('owner_id', '') or '—'}")
    print_info(f"Description: {description.get('description', '') or '—'}")
    print_info(
        "Default roles: "
        + ", ".join(description.get("default_role_templates", []))
    )
    print_info(
        "Shared memory mounts: "
        + ", ".join(description.get("shared_memory_mounts", []))
    )


def handle_genesis_member_spawn(args: argparse.Namespace) -> None:
    """Spawn the default roles for a family member sub-hive."""
    queen = QueenSystem()
    results = queen.spawn_hive(
        getattr(args, "hive_template_id", "") or "member_hive_v1",
        created_by=args.created_by,
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
    )

    payload = [result.to_dict() for result in results]
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    hive_template_id = getattr(args, "hive_template_id", "") or "member_hive_v1"
    print_success(f"Spawned {len(payload)} node(s) from hive template {hive_template_id}")
    for item in payload:
        print_info(
            f"- {item['node_id']} ← {item['role_template_id']} ({item['assembly']['sovereignty_level']})"
        )


def handle_genesis_family_describe(args: argparse.Namespace) -> None:
    """Describe the family hub hive template."""
    queen = QueenSystem()
    description = queen.describe_hive_template(
        getattr(args, "hive_template_id", "") or "family_hive_v1"
    )

    if getattr(args, "json", False):
        _print_queen_json(description)
        return

    print_success(f"Family hive template: {description['template_id']}")
    print_info(f"Version: {description['version']}")
    print_info(f"Owner: {description.get('owner_id', '') or '—'}")
    print_info(f"Description: {description.get('description', '') or '—'}")
    print_info(
        "Default roles: "
        + ", ".join(description.get("default_role_templates", []))
    )
    print_info(
        "Shared memory mounts: "
        + ", ".join(description.get("shared_memory_mounts", []))
    )


def handle_genesis_family_spawn(args: argparse.Namespace) -> None:
    """Spawn the default roles for the family hub hive."""
    queen = QueenSystem()
    results = queen.spawn_hive(
        getattr(args, "hive_template_id", "") or "family_hive_v1",
        created_by=args.created_by,
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
    )

    payload = [result.to_dict() for result in results]
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    hive_template_id = getattr(args, "hive_template_id", "") or "family_hive_v1"
    print_success(f"Spawned {len(payload)} node(s) from hive template {hive_template_id}")
    for item in payload:
        print_info(
            f"- {item['node_id']} ← {item['role_template_id']} ({item['assembly']['sovereignty_level']})"
        )


def handle_genesis_personal_describe(args: argparse.Namespace) -> None:
    """Describe the personal hive template."""
    queen = QueenSystem()
    description = queen.describe_hive_template(
        getattr(args, "hive_template_id", "") or "personal_hive_v1"
    )

    if getattr(args, "json", False):
        _print_queen_json(description)
        return

    print_success(f"Personal hive template: {description['template_id']}")
    print_info(f"Version: {description['version']}")
    print_info(f"Owner: {description.get('owner_id', '') or '—'}")
    print_info(f"Description: {description.get('description', '') or '—'}")
    print_info(
        "Default roles: "
        + ", ".join(description.get("default_role_templates", []))
    )
    print_info(
        "Shared memory mounts: "
        + ", ".join(description.get("shared_memory_mounts", []))
    )


def handle_genesis_personal_spawn(args: argparse.Namespace) -> None:
    """Spawn the default roles for the personal hive."""
    queen = QueenSystem()
    results = queen.spawn_hive(
        getattr(args, "hive_template_id", "") or "personal_hive_v1",
        created_by=args.created_by,
        hive_id=getattr(args, "hive_id", "") or "",
        parent_node_id=getattr(args, "parent_node_id", "") or "",
        owner_id=getattr(args, "owner_id", "") or "",
    )

    payload = [result.to_dict() for result in results]
    if getattr(args, "json", False):
        _print_queen_json(payload)
        return

    hive_template_id = getattr(args, "hive_template_id", "") or "personal_hive_v1"
    print_success(f"Spawned {len(payload)} node(s) from hive template {hive_template_id}")
    for item in payload:
        print_info(
            f"- {item['node_id']} ← {item['role_template_id']} ({item['assembly']['sovereignty_level']})"
        )


# ---------------------------------------------------------------------------
# Main dispatcher
# ---------------------------------------------------------------------------


def handle_genesis(args: argparse.Namespace) -> None:
    """Dispatch genesis subcommand."""
    cmd = args.genesis_cmd

    if cmd == "archetype":
        archetype_cmd = args.archetype_cmd
        if archetype_cmd == "list":
            handle_genesis_archetype_list(args)
        elif archetype_cmd == "distill":
            handle_genesis_archetype_distill(args)
        else:
            print_error(f"Unknown archetype subcommand: {archetype_cmd}")
            sys.exit(1)
    elif cmd == "ego":
        ego_cmd = args.ego_cmd
        if ego_cmd == "spark":
            handle_genesis_ego_spark(args)
        elif ego_cmd == "sense":
            handle_genesis_ego_sense(args)
        else:
            print_error(f"Unknown ego subcommand: {ego_cmd}")
            sys.exit(1)
    elif cmd == "spore":
        handle_genesis_spore_distill(args)
    elif cmd == "hive":
        hive_cmd = args.hive_cmd
        if hive_cmd == "list":
            handle_genesis_hive_list(args)
        elif hive_cmd == "overview":
            handle_genesis_hive_overview(args)
        elif hive_cmd == "linkage":
            handle_genesis_hive_linkage(args)
        else:
            print_error(f"Unknown hive subcommand: {hive_cmd}")
            sys.exit(1)
    elif cmd == "role":
        role_cmd = args.role_cmd
        if role_cmd == "list":
            handle_genesis_role_list(args)
        else:
            print_error(f"Unknown role subcommand: {role_cmd}")
            sys.exit(1)
    elif cmd == "queen":
        queen_cmd = args.queen_cmd
        if queen_cmd == "describe":
            handle_genesis_queen_describe(args)
        elif queen_cmd == "spawn-role":
            handle_genesis_queen_spawn_role(args)
        elif queen_cmd == "spawn-hive":
            handle_genesis_queen_spawn_hive(args)
        else:
            print_error(f"Unknown queen subcommand: {queen_cmd}")
            sys.exit(1)
    elif cmd == "twin":
        twin_cmd = args.twin_cmd
        if twin_cmd == "describe":
            handle_genesis_twin_describe(args)
        elif twin_cmd == "spawn":
            handle_genesis_twin_spawn(args)
        else:
            print_error(f"Unknown twin subcommand: {twin_cmd}")
            sys.exit(1)
    elif cmd == "steward":
        steward_cmd = args.steward_cmd
        if steward_cmd == "describe":
            handle_genesis_steward_describe(args)
        elif steward_cmd == "spawn":
            handle_genesis_steward_spawn(args)
        else:
            print_error(f"Unknown steward subcommand: {steward_cmd}")
            sys.exit(1)
    elif cmd == "work":
        work_cmd = args.work_cmd
        if work_cmd == "describe":
            handle_genesis_work_describe(args)
        elif work_cmd == "spawn":
            handle_genesis_work_spawn(args)
        else:
            print_error(f"Unknown work subcommand: {work_cmd}")
            sys.exit(1)
    elif cmd == "health":
        health_cmd = args.health_cmd
        if health_cmd == "describe":
            handle_genesis_health_describe(args)
        elif health_cmd == "spawn":
            handle_genesis_health_spawn(args)
        else:
            print_error(f"Unknown health subcommand: {health_cmd}")
            sys.exit(1)
    elif cmd == "historian":
        historian_cmd = args.historian_cmd
        if historian_cmd == "describe":
            handle_genesis_historian_describe(args)
        elif historian_cmd == "spawn":
            handle_genesis_historian_spawn(args)
        else:
            print_error(f"Unknown historian subcommand: {historian_cmd}")
            sys.exit(1)
    elif cmd == "member":
        member_cmd = args.member_cmd
        if member_cmd == "describe":
            handle_genesis_member_describe(args)
        elif member_cmd == "spawn":
            handle_genesis_member_spawn(args)
        else:
            print_error(f"Unknown member subcommand: {member_cmd}")
            sys.exit(1)
    elif cmd == "family":
        family_cmd = args.family_cmd
        if family_cmd == "describe":
            handle_genesis_family_describe(args)
        elif family_cmd == "spawn":
            handle_genesis_family_spawn(args)
        else:
            print_error(f"Unknown family subcommand: {family_cmd}")
            sys.exit(1)
    elif cmd == "personal":
        personal_cmd = args.personal_cmd
        if personal_cmd == "describe":
            handle_genesis_personal_describe(args)
        elif personal_cmd == "spawn":
            handle_genesis_personal_spawn(args)
        else:
            print_error(f"Unknown personal subcommand: {personal_cmd}")
            sys.exit(1)
    else:
        print_error(f"Unknown genesis subcommand: {cmd}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_genesis_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos genesis' subcommand with its sub-subcommands."""
    genesis_parser = subparsers.add_parser(
        "genesis",
        help="Genesis system management (archetype, ego, spore, queen)",
        description=(
            "Manage the B-OS Genesis system.\n\n"
            "The Genesis system provides:\n"
            "  archetype  - Prototype management (list/distill)\n"
            "  ego        - Ego engine operations (spark/sense)\n"
            "  spore      - Spore distillation\n\n"
            "  hive       - Hive template listing\n\n"

            "  queen      - Template-driven hive spawning\n\n"
            "  twin       - Digital twin MVP manifest and spawn flow\n\n"
            "  steward    - Digital steward MVP manifest and spawn flow\n\n"
            "  work       - Work assistant MVP manifest and spawn flow\n\n"
            "  health     - Family health assistant MVP manifest and spawn flow\n\n"
            "  historian  - Reserved historian MVP manifest and spawn flow\n\n"
            "  member     - Family member sub-hive manifest and spawn flow\n\n"
            "  family     - Family hub hive manifest and spawn flow\n\n"
            "  personal   - Personal hive manifest and spawn flow\n\n"
            "  linkage    - Personal/family linkage view\n\n"
            "Most operations require the daemon to be running; queen template\n"
            "operations run locally against the template library."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    genesis_subparsers = genesis_parser.add_subparsers(
        dest="genesis_cmd",
        required=True,
    )

    # ------------------------------------------------------------------
    # archetype subcommand
    # ------------------------------------------------------------------
    archetype_parser = genesis_subparsers.add_parser(
        "archetype",
        help="Archetype management",
    )
    archetype_subparsers = archetype_parser.add_subparsers(
        dest="archetype_cmd",
        required=True,
    )

    # archetype list
    archetype_subparsers.add_parser(
        "list",
        help="List available archetypes",
    )

    # archetype distill
    archetype_distill_parser = archetype_subparsers.add_parser(
        "distill",
        help="Distill a new archetype from experience",
    )
    archetype_distill_parser.add_argument(
        "--source",
        required=True,
        help="Source for distillation",
    )
    archetype_distill_parser.add_argument(
        "--name",
        required=True,
        help="Name for the new archetype",
    )

    # ------------------------------------------------------------------
    # ego subcommand
    # ------------------------------------------------------------------
    ego_parser = genesis_subparsers.add_parser(
        "ego",
        help="Ego engine operations",
    )
    ego_subparsers = ego_parser.add_subparsers(
        dest="ego_cmd",
        required=True,
    )

    # ego spark
    ego_spark_parser = ego_subparsers.add_parser(
        "spark",
        help="Spark the Ego engine",
    )
    ego_spark_parser.add_argument(
        "--context",
        help="Optional context for sparking",
    )

    # ego sense
    ego_sense_parser = ego_subparsers.add_parser(
        "sense",
        help="Sense through the Ego engine",
    )
    ego_sense_parser.add_argument(
        "--input",
        required=True,
        help="Input for sense operation",
    )

    # ------------------------------------------------------------------
    # spore subcommand
    # ------------------------------------------------------------------
    spore_parser = genesis_subparsers.add_parser(
        "spore",
        help="Spore distillation",
    )
    spore_parser.add_argument(
        "--source",
        required=True,
        help="Source for spore distillation",
    )

    # ------------------------------------------------------------------
    # role subcommand
    # ------------------------------------------------------------------
    role_parser = genesis_subparsers.add_parser(
        "role",
        help="Role template listing",
    )
    role_subparsers = role_parser.add_subparsers(
        dest="role_cmd",
        required=True,
    )

    role_list_parser = role_subparsers.add_parser(
        "list",
        help="List available role templates",
    )
    role_list_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # hive subcommand
    # ------------------------------------------------------------------
    hive_parser = genesis_subparsers.add_parser(
        "hive",
        help="Hive template listing",
    )
    hive_subparsers = hive_parser.add_subparsers(
        dest="hive_cmd",
        required=True,
    )

    hive_list_parser = hive_subparsers.add_parser(
        "list",
        help="List available hive templates",
    )
    hive_list_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    hive_overview_parser = hive_subparsers.add_parser(
        "overview",
        help="Render a grouped hive template overview",
    )
    hive_overview_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    hive_linkage_parser = hive_subparsers.add_parser(
        "linkage",
        help="Render a linkage view between personal and family hive templates",
    )
    hive_linkage_parser.add_argument(
        "--personal-hive-template-id",
        default="personal_hive_v1",
        help="Personal hive template identifier",
    )
    hive_linkage_parser.add_argument(
        "--family-hive-template-id",
        default="family_hive_v1",
        help="Family hive template identifier",
    )
    hive_linkage_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # queen subcommand
    # ------------------------------------------------------------------
    queen_parser = genesis_subparsers.add_parser(
        "queen",
        help="Queen system operations",
    )
    queen_subparsers = queen_parser.add_subparsers(
        dest="queen_cmd",
        required=True,
    )

    queen_describe_parser = queen_subparsers.add_parser(
        "describe",
        help="Describe a hive template",
    )
    queen_describe_parser.add_argument(
        "hive_template_id",
        help="Hive template identifier",
    )
    queen_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    queen_spawn_role_parser = queen_subparsers.add_parser(
        "spawn-role",
        help="Spawn a single node from a role template",
    )
    queen_spawn_role_parser.add_argument(
        "role_template_id",
        help="Role template identifier",
    )
    queen_spawn_role_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the node",
    )
    queen_spawn_role_parser.add_argument(
        "--hive-template-id",
        default="",
        help="Hive template to use as the default template source",
    )
    queen_spawn_role_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the node",
    )
    queen_spawn_role_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    queen_spawn_role_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    queen_spawn_role_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    queen_spawn_role_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    queen_spawn_hive_parser = queen_subparsers.add_parser(
        "spawn-hive",
        help="Spawn the default roles for a hive template",
    )
    queen_spawn_hive_parser.add_argument(
        "hive_template_id",
        help="Hive template identifier",
    )
    queen_spawn_hive_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the hive",
    )
    queen_spawn_hive_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the spawned nodes",
    )
    queen_spawn_hive_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier for the spawned nodes",
    )
    queen_spawn_hive_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier for the spawned nodes",
    )
    queen_spawn_hive_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # twin subcommand
    # ------------------------------------------------------------------
    twin_parser = genesis_subparsers.add_parser(
        "twin",
        help="Digital twin MVP operations",
    )
    twin_subparsers = twin_parser.add_subparsers(
        dest="twin_cmd",
        required=True,
    )

    twin_describe_parser = twin_subparsers.add_parser(
        "describe",
        help="Describe the default digital twin template manifest",
    )
    twin_describe_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template identifier to use as the twin context",
    )
    twin_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    twin_spawn_parser = twin_subparsers.add_parser(
        "spawn",
        help="Spawn a digital twin node from the default template",
    )
    twin_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the digital twin",
    )
    twin_spawn_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template to use as the default template source",
    )
    twin_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the twin",
    )
    twin_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    twin_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    twin_spawn_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    twin_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # steward subcommand
    # ------------------------------------------------------------------
    steward_parser = genesis_subparsers.add_parser(
        "steward",
        help="Digital steward MVP operations",
    )
    steward_subparsers = steward_parser.add_subparsers(
        dest="steward_cmd",
        required=True,
    )

    steward_describe_parser = steward_subparsers.add_parser(
        "describe",
        help="Describe the default digital steward template manifest",
    )
    steward_describe_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template identifier to use as the steward context",
    )
    steward_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    steward_spawn_parser = steward_subparsers.add_parser(
        "spawn",
        help="Spawn a digital steward node from the default template",
    )
    steward_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the digital steward",
    )
    steward_spawn_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template to use as the default template source",
    )
    steward_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the steward",
    )
    steward_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    steward_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    steward_spawn_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    steward_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # work subcommand
    # ------------------------------------------------------------------
    work_parser = genesis_subparsers.add_parser(
        "work",
        help="Work assistant MVP operations",
    )
    work_subparsers = work_parser.add_subparsers(
        dest="work_cmd",
        required=True,
    )

    work_describe_parser = work_subparsers.add_parser(
        "describe",
        help="Describe the default work assistant template manifest",
    )
    work_describe_parser.add_argument(
        "--hive-template-id",
        default="work_hive_v1",
        help="Hive template identifier to use as the work context",
    )
    work_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    work_spawn_parser = work_subparsers.add_parser(
        "spawn",
        help="Spawn a work assistant node from the default template",
    )
    work_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the work assistant",
    )
    work_spawn_parser.add_argument(
        "--hive-template-id",
        default="work_hive_v1",
        help="Hive template to use as the default template source",
    )
    work_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the work assistant",
    )
    work_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    work_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    work_spawn_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    work_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # health subcommand
    # ------------------------------------------------------------------
    health_parser = genesis_subparsers.add_parser(
        "health",
        help="Family health assistant MVP operations",
    )
    health_subparsers = health_parser.add_subparsers(
        dest="health_cmd",
        required=True,
    )

    health_describe_parser = health_subparsers.add_parser(
        "describe",
        help="Describe the default family health assistant template manifest",
    )
    health_describe_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template identifier to use as the family health context",
    )
    health_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    health_spawn_parser = health_subparsers.add_parser(
        "spawn",
        help="Spawn a family health assistant node from the default template",
    )
    health_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the family health assistant",
    )
    health_spawn_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template to use as the default template source",
    )
    health_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the family health assistant",
    )
    health_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    health_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    health_spawn_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    health_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # historian subcommand
    # ------------------------------------------------------------------
    historian_parser = genesis_subparsers.add_parser(
        "historian",
        help="Reserved historian MVP operations",
    )
    historian_subparsers = historian_parser.add_subparsers(
        dest="historian_cmd",
        required=True,
    )

    historian_describe_parser = historian_subparsers.add_parser(
        "describe",
        help="Describe the default reserved historian template manifest",
    )
    historian_describe_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template identifier to use as the historian context",
    )
    historian_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    historian_spawn_parser = historian_subparsers.add_parser(
        "spawn",
        help="Spawn a reserved historian node from the default template",
    )
    historian_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the reserved historian",
    )
    historian_spawn_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template to use as the default template source",
    )
    historian_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the historian",
    )
    historian_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    historian_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    historian_spawn_parser.add_argument(
        "--node-id",
        default="",
        help="Explicit node identifier",
    )
    historian_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # member subcommand
    # ------------------------------------------------------------------
    member_parser = genesis_subparsers.add_parser(
        "member",
        help="Family member sub-hive operations",
    )
    member_subparsers = member_parser.add_subparsers(
        dest="member_cmd",
        required=True,
    )

    member_describe_parser = member_subparsers.add_parser(
        "describe",
        help="Describe the default family member hive template",
    )
    member_describe_parser.add_argument(
        "--hive-template-id",
        default="member_hive_v1",
        help="Hive template identifier to use as the member context",
    )
    member_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    member_spawn_parser = member_subparsers.add_parser(
        "spawn",
        help="Spawn the default roles for a family member hive",
    )
    member_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the family member hive",
    )
    member_spawn_parser.add_argument(
        "--hive-template-id",
        default="member_hive_v1",
        help="Hive template to use as the default template source",
    )
    member_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the member hive",
    )
    member_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    member_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    member_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # family subcommand
    # ------------------------------------------------------------------
    family_parser = genesis_subparsers.add_parser(
        "family",
        help="Family hub hive operations",
    )
    family_subparsers = family_parser.add_subparsers(
        dest="family_cmd",
        required=True,
    )

    family_describe_parser = family_subparsers.add_parser(
        "describe",
        help="Describe the default family hive template",
    )
    family_describe_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template identifier to use as the family context",
    )
    family_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    family_spawn_parser = family_subparsers.add_parser(
        "spawn",
        help="Spawn the default roles for the family hive",
    )
    family_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the family hive",
    )
    family_spawn_parser.add_argument(
        "--hive-template-id",
        default="family_hive_v1",
        help="Hive template to use as the default template source",
    )
    family_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the family hive",
    )
    family_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    family_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    family_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    # ------------------------------------------------------------------
    # personal subcommand
    # ------------------------------------------------------------------
    personal_parser = genesis_subparsers.add_parser(
        "personal",
        help="Personal hive operations",
    )
    personal_subparsers = personal_parser.add_subparsers(
        dest="personal_cmd",
        required=True,
    )

    personal_describe_parser = personal_subparsers.add_parser(
        "describe",
        help="Describe the default personal hive template",
    )
    personal_describe_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template identifier to use as the personal context",
    )
    personal_describe_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )

    personal_spawn_parser = personal_subparsers.add_parser(
        "spawn",
        help="Spawn the default roles for the personal hive",
    )
    personal_spawn_parser.add_argument(
        "--created-by",
        required=True,
        help="Actor creating the personal hive",
    )
    personal_spawn_parser.add_argument(
        "--hive-template-id",
        default="personal_hive_v1",
        help="Hive template to use as the default template source",
    )
    personal_spawn_parser.add_argument(
        "--hive-id",
        default="",
        help="Explicit hive identity for the personal hive",
    )
    personal_spawn_parser.add_argument(
        "--parent-node-id",
        default="",
        help="Explicit parent node identifier",
    )
    personal_spawn_parser.add_argument(
        "--owner-id",
        default="",
        help="Explicit owner identifier",
    )
    personal_spawn_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )
