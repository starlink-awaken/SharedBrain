#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for authority_audit.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
Authority Audit Tool

This tool audits the Authority field in markdown files to ensure:
1. All files have Authority field
2. Authority references exist
3. All files can trace back to root nodes
4. No circular dependencies
5. Upstream files comply with their own constraints

Usage:
    python bin/devtools/governance/auditors/authority_auditor.py [options]

Options:
    --format    Output format: text, tree, json (default: text)
    --filter    Filter specific path or pattern
    --verbose   Show detailed information
"""

import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import click


@dataclass
class FileInfo:
    """Information about a file with YAML frontmatter."""

    path: str
    relative_path: str
    type: str = ""
    status: str = ""
    authority: list[str] = field(default_factory=list)
    layer: str = ""
    constraint: str = ""
    has_authority: bool = False
    has_frontmatter: bool = False
    yaml_errors: list[str] = field(default_factory=list)


@dataclass
class AuditResult:
    """Result of authority audit."""

    total_files: int = 0
    files_with_frontmatter: int = 0
    files_with_authority: int = 0
    missing_authority: list[str] = field(default_factory=list)
    broken_references: list[tuple[str, str]] = field(default_factory=list)
    circular_dependencies: list[list[str]] = field(default_factory=list)
    orphan_nodes: list[str] = field(default_factory=list)
    authority_chains: dict[str, list[str]] = field(default_factory=dict)
    invalid_constraints: list[tuple[str, str, str]] = field(
        default_factory=list
    )  # (file, constraint, reason)
    authority_conflicts: list[tuple[str, list[str]]] = field(
        default_factory=list
    )  # (file, conflicting_authorities)
    constraint_violations: list[tuple[str, str, str]] = field(
        default_factory=list
    )  # (file, upstream_constraint, violation_desc)
    graphviz_path: str = ""  # Path to generated graphviz visualization


class AuthorityAuditor:
    """Audits authority fields in markdown files."""

    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir).resolve()
        self.files: dict[str, FileInfo] = {}
        self.file_index: dict[str, list[str]] = defaultdict(list)  # filename -> relative paths
        self.authority_graph: dict[str, list[str]] = defaultdict(list)  # child -> parents
        self.audit_result: AuditResult | None = None  # Store audit result
        self._status_to_stderr = False

    def set_status_to_stderr(self, enabled: bool) -> None:
        """Route progress logs to stderr, preserving stdout for machine-readable output."""
        self._status_to_stderr = enabled

    def _status(self, message: str) -> None:
        """Emit a progress or warning message."""
        click.echo(message, err=self._status_to_stderr)

    @staticmethod
    def _is_reference_authority(authority: str) -> bool:
        """Return whether an Authority value should be resolved as a markdown reference."""
        normalized = authority.strip()
        if not normalized:
            return False
        if normalized.upper() == "SELF":
            return True
        return normalized.endswith(".md") or ".md#" in normalized

    def scan_files(self) -> None:
        """Scan all markdown files in the project."""
        self._status(f"🔍 Scanning files in {self.root_dir}...")

        for md_file in self.root_dir.rglob("*.md"):
            # Skip hidden files and common ignore patterns
            relative_parts = md_file.relative_to(self.root_dir).parts
            if any(part.startswith(".") for part in relative_parts):
                continue

            self._parse_file(md_file)

            # Build index for quick lookup
            relative_path = str(md_file.relative_to(self.root_dir))
            self.file_index[md_file.name].append(relative_path)

        self._status(f"✓ Found {len(self.files)} markdown files")

    def _parse_file(self, file_path: Path) -> None:
        """Parse YAML frontmatter from a markdown file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError as e:
            self._status(f"⚠️  Failed to read {file_path}: {e}")
            return

        # Check for YAML frontmatter
        frontmatter_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        has_frontmatter = frontmatter_match is not None

        file_info = FileInfo(
            path=str(file_path),
            relative_path=str(file_path.relative_to(self.root_dir)),
            has_frontmatter=has_frontmatter,
        )

        if has_frontmatter:
            self._parse_frontmatter(frontmatter_match.group(1), file_info)

        self.files[file_info.relative_path] = file_info

    def _parse_frontmatter(self, frontmatter: str, file_info: FileInfo) -> None:
        """Parse YAML frontmatter fields."""
        lines = frontmatter.split("\n")
        in_authority_block = False

        for _i, line in enumerate(lines):
            line = line.rstrip()

            # Detect authority list block
            if line.strip().startswith("Authority:"):
                in_authority_block = True
                # Check if inline (same line)
                if ":" in line:
                    value = line.split(":", 1)[1].strip()
                    if value and value != "[":
                        # Inline single or comma-separated
                        self._parse_authority_value(value, file_info)
                        in_authority_block = False
                continue

            # Parse list items under Authority:
            if in_authority_block:
                stripped = line.strip()
                if stripped.startswith("-"):
                    # List item
                    value = stripped[1:].strip().strip("'").strip('"')
                    if value:
                        file_info.authority.append(value)
                elif not stripped or stripped.startswith("#"):
                    # Empty line or comment
                    continue
                else:
                    # End of authority block (new key found)
                    in_authority_block = False
                    self._parse_yaml_line(line, file_info)
                continue

            # Parse regular YAML key-value pairs
            if ":" in line:
                self._parse_yaml_line(line, file_info)

        # Mark file as having authority if any were parsed
        if file_info.authority:
            file_info.has_authority = True

    def _parse_authority_value(self, value: str, file_info: FileInfo) -> None:
        """Parse Authority field value (supports list, comma-separated, single)."""
        value = value.strip()

        # Handle empty or None
        if not value or value in ["", "[]", "null"]:
            return

        # Handle list format: [item1, item2]
        if value.startswith("[") and value.endswith("]"):
            items = value[1:-1].split(",")
            for item in items:
                item = item.strip().strip("'").strip('"')
                if item:
                    file_info.authority.append(item)
        # Handle comma-separated: item1, item2
        elif "," in value:
            items = value.split(",")
            for item in items:
                item = item.strip().strip("'").strip('"')
                if item:
                    file_info.authority.append(item)
        # Handle single value
        else:
            file_info.authority.append(value)

    def _parse_yaml_line(self, line: str, file_info: FileInfo) -> None:
        """Parse a single YAML key-value line."""
        line = line.strip()
        if ":" not in line:
            return

        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')

        if key == "Type":
            file_info.type = value
        elif key == "Status":
            file_info.status = value
        elif key == "Authority":
            # Handled separately in _parse_frontmatter
            pass
        elif key == "Layer":
            file_info.layer = value
        elif key == "Constraint":
            file_info.constraint = value

    def _resolve_authority_path(self, authority: str, from_file: str) -> str | None:
        """Resolve an authority reference to a scanned relative markdown path."""
        if not self._is_reference_authority(authority):
            return None

        # Handle SELF
        if authority.upper() == "SELF":
            return None  # Root node

        authority_path = Path(authority)
        from_dir = (self.root_dir / from_file).parent

        def _to_relative_key(candidate: Path) -> str | None:
            try:
                resolved = candidate.resolve(strict=False)
                relative = resolved.relative_to(self.root_dir)
            except ValueError:
                return None
            relative_key = str(relative)
            return relative_key if relative_key in self.files else None

        seen_candidates: set[str] = set()

        def _try(candidate: Path) -> str | None:
            relative_key = _to_relative_key(candidate)
            if relative_key is None or relative_key in seen_candidates or relative_key == from_file:
                return None
            seen_candidates.add(relative_key)
            return relative_key

        if authority_path.is_absolute():
            return _try(authority_path)

        if authority.startswith("./") or authority.startswith("../"):
            resolved = _try(from_dir / authority_path)
            if resolved is not None:
                return resolved
        else:
            if len(authority_path.parts) == 1:
                current_dir = from_dir
                root_dir = self.root_dir
                while True:
                    resolved = _try(current_dir / authority_path)
                    if resolved is not None:
                        return resolved
                    if current_dir == root_dir:
                        break
                    current_dir = current_dir.parent

                filename_matches = [match for match in self.file_index.get(authority_path.name, []) if match != from_file]
                if len(filename_matches) == 1:
                    return filename_matches[0]
            else:
                resolved = _try(self.root_dir / authority_path)
                if resolved is not None:
                    return resolved
                resolved = _try(from_dir / authority_path)
                if resolved is not None:
                    return resolved

            resolved = _try(self.root_dir / "nucleus" / authority_path)
            if resolved is not None:
                return resolved

        return None

    def build_graph(self) -> None:
        """Build the authority graph."""
        self._status("🔗 Building authority graph...")

        for file_path, file_info in self.files.items():
            if file_info.has_authority and file_info.authority:
                for authority in file_info.authority:
                    resolved = self._resolve_authority_path(authority, file_path)
                    if resolved is not None:
                        self.authority_graph[file_path].append(resolved)

        self._status(f"✓ Built graph with {len(self.authority_graph)} authority links")

    def detect_circular_dependencies(self) -> list[list[str]]:
        """Detect circular dependencies using DFS."""
        self._status("🔄 Detecting circular dependencies...")

        visited: set[str] = set()
        recursion_stack: set[str] = set()
        cycles: list[list[str]] = []

        def dfs(node: str, path: list[str]) -> None:
            if node in recursion_stack:
                # Found a cycle
                cycle_start = path.index(node)
                cycles.append(path[cycle_start:] + [node])
                return

            if node in visited:
                return

            visited.add(node)
            recursion_stack.add(node)

            for parent in self.authority_graph.get(node, []):
                dfs(parent, path + [node])

            recursion_stack.remove(node)

        for node in self.authority_graph:
            if node not in visited:
                dfs(node, [])

        if cycles:
            self._status(f"⚠️  Found {len(cycles)} circular dependencies")
        else:
            self._status("✓ No circular dependencies found")

        return cycles

    def find_root_nodes(self) -> list[str]:
        """Find root nodes (files with Authority: SELF or no authority)."""
        roots: set[str] = set()

        for file_path, file_info in self.files.items():
            if not file_info.has_authority:
                roots.add(file_path)
            elif any(auth.upper() == "SELF" for auth in file_info.authority):
                roots.add(file_path)
            elif not any(self._is_reference_authority(auth) for auth in file_info.authority):
                roots.add(file_path)

        return list(roots)

    def find_orphan_nodes(self) -> list[str]:
        """Find files that cannot trace back to any root node."""
        self._status("🏝️  Finding orphan nodes...")

        roots = self.find_root_nodes()
        reachable: set[str] = set()

        # BFS from all roots
        from collections import deque

        for root in roots:
            queue = deque([root])
            while queue:
                node = queue.popleft()
                if node in reachable:
                    continue
                reachable.add(node)

                # Find children (files that reference this node)
                for child, parents in self.authority_graph.items():
                    if node in parents and child not in reachable:
                        queue.append(child)

        orphans = [f for f in self.files if f not in reachable]

        if orphans:
            self._status(f"⚠️  Found {len(orphans)} orphan nodes")
        else:
            self._status("✓ No orphan nodes found")

        return orphans

    def trace_authority_chain(self, file_path: str, max_depth: int = 20) -> list[str]:
        """Trace the authority chain for a file."""
        chain = []
        current = file_path
        visited = set()

        for _ in range(max_depth):
            if current in visited:
                break  # Circular reference
            visited.add(current)

            chain.append(current)

            file_info = self.files.get(current)
            if not file_info or not file_info.has_authority or not file_info.authority:
                break

            authority = next(
                (candidate for candidate in file_info.authority if self._is_reference_authority(candidate)),
                None,
            )
            if authority is None:
                break
            resolved = self._resolve_authority_path(authority, current)

            if not resolved or authority.upper() == "SELF":
                break

            current = resolved

        return chain

    def detect_authority_conflicts(self) -> list[tuple[str, list[str]]]:
        """Detect conflicts between multiple authorities in a file."""
        self._status("🔍 Detecting authority conflicts...")

        conflicts: list[tuple[str, list[str]]] = []

        for file_path, file_info in self.files.items():
            reference_authorities = [
                authority for authority in file_info.authority if self._is_reference_authority(authority)
            ]
            if len(reference_authorities) > 1:
                # Check for conflicting authorities
                # Rule 1: Authorities should be from similar layers
                layers = set()
                for auth in reference_authorities:
                    resolved = self._resolve_authority_path(auth, file_path)
                    auth_file_info = self.files.get(resolved) if resolved else None
                    if auth_file_info and auth_file_info.layer:
                        layers.add(auth_file_info.layer)

                # If authorities span multiple distant layers, flag as potential conflict
                if len(layers) > 1:
                    # Check if layers are too far apart
                    layer_nums = []
                    for layer in layers:
                        # Extract layer number (e.g., "L0" -> 0, "D" -> 0)
                        match = re.search(r"[LD]-?(\d+)?", layer)
                        if match:
                            num = match.group(1)
                            layer_nums.append(int(num) if num else 0)

                    if layer_nums and (max(layer_nums) - min(layer_nums) > 2):
                        conflicts.append((file_path, file_info.authority))

                # Rule 2: Check for duplicate authority types
                auth_types = []
                for auth in reference_authorities:
                    # Extract type from filename (e.g., "AX01" -> axiom, "ST01" -> standard)
                    type_match = re.search(
                        r"-(AX|ST|GN|CE|CT|LG|ON|PH|VS|RM|PT|HER|ACT|SYS|CO|GE|XX|PR|AD|SE|AU|MT|OP|TO|SC|TE|WR|WA|AR|TR|SE|US|SY)[0-9]+",
                        auth,
                    )
                    if type_match:
                        auth_type = type_match.group(1)
                        if auth_type in auth_types:
                            conflicts.append((file_path, file_info.authority))
                            break
                        auth_types.append(auth_type)

        if conflicts:
            self._status(f"⚠️  Found {len(conflicts)} potential authority conflicts")
        else:
            self._status("✓ No authority conflicts found")

        return conflicts

    def validate_constraint_propagation(self) -> list[tuple[str, str, str]]:
        """Validate that files comply with upstream constraints."""
        self._status("📜 Validating constraint propagation...")

        violations: list[tuple[str, str, str]] = []

        for file_path, file_info in self.files.items():
            if not file_info.has_authority or not file_info.authority:
                continue

            # Trace authority chain to get all upstream files
            chain = self.trace_authority_chain(file_path)

            # Check each upstream file's constraint
            for upstream_path in chain[1:]:  # Skip self
                upstream_info = self.files.get(upstream_path)
                if not upstream_info or not upstream_info.constraint:
                    continue

                # Simple constraint validation rules
                constraint = upstream_info.constraint

                # Rule: [!!] means critical constraint, file must not have relaxed constraint
                if "[!!]" in constraint:
                    # Check if current file has weaker constraint
                    if "[?]" in file_info.constraint or file_info.constraint.strip() == "":
                        violations.append(
                            (file_path, constraint, "Critical upstream constraint not respected")
                        )
                    elif "[!!]" not in file_info.constraint and file_info.constraint:
                        violations.append(
                            (
                                file_path,
                                constraint,
                                "Upstream critical constraint requires at least [!]",
                            )
                        )

                # Rule: Type-specific constraints
                # If upstream is Genesis, file should follow Genesis rules
                if "genesis" in upstream_info.type.lower():
                    if file_info.layer and file_info.layer != "L0":
                        violations.append(
                            (file_path, constraint, "Genesis-derived files should be in L0 layer")
                        )

                # Rule: Document standard constraints
                if "document_standard" in upstream_path.lower():
                    # Check if file has formalism summary and constraint matrix
                    file_content = Path(file_info.path).read_text(encoding="utf-8")
                    if "## 0. 形式化摘要" not in file_content:
                        violations.append(
                            (
                                file_path,
                                constraint,
                                "Missing formalism summary (required by document standard)",
                            )
                        )
                    elif "## 1. 约束矩阵" not in file_content:
                        violations.append(
                            (
                                file_path,
                                constraint,
                                "Missing constraint matrix (required by document standard)",
                            )
                        )

        if violations:
            self._status(f"⚠️  Found {len(violations)} constraint violations")
        else:
            self._status("✓ No constraint violations found")

        return violations

    def generate_graphviz(self, output_path: str = "authority_graph.dot") -> str:
        """Generate Graphviz visualization of authority graph."""
        self._status(f"🎨 Generating Graphviz visualization: {output_path}")

        try:
            from graphviz import Digraph
        except ImportError:
            self._status("⚠️  Graphviz not installed. Install with: pip install graphviz")
            return ""

        # Create graph
        dot = Digraph(comment="Authority Graph", format="png")

        # Add nodes and edges
        for file_path, file_info in self.files.items():
            if file_info.has_authority:
                # Style based on file type
                node_color = self._get_node_color(file_info.type, file_info.layer)
                label = file_info.relative_path.split("/")[-1][:30]  # Shorten label
                dot.node(file_path, label=label, color=node_color, shape="box")

                # Add edges to authorities
                for authority in file_info.authority:
                    resolved = self._resolve_authority_path(authority, file_path)
                    if resolved:
                        # Check if resolved is a file in our graph
                        if resolved in self.files:
                            dot.edge(file_path, resolved, label="authority")
                        elif authority.upper() == "SELF":
                            # Self authority - add as special root node
                            root_id = f"SELF_{file_path}"
                            dot.node(
                                root_id, label="SELF", color="red", shape="ellipse", style="filled"
                            )
                            dot.edge(file_path, root_id, label="root")

        # Render graph
        try:
            output_file = dot.render(output_path, cleanup=True, format="png")
            self._status(f"✓ Graphviz visualization saved to: {output_file}")
            return output_file
        except OSError as e:
            self._status(f"⚠️  Failed to render Graphviz: {e}")
            return ""

    def _get_node_color(self, file_type: str, layer: str) -> str:
        """Get node color based on file type and layer."""
        type_colors = {
            "Domain": "lightblue",
            "DNA": "lightgreen",
            "Gene": "lightgreen",
            "Law": "lightyellow",
            "Cell": "lightcoral",
            "Architecture": "lavender",
            "Implementation": "lightcyan",
        }
        return type_colors.get(file_type, "white")

    def auto_fix_broken_references(self) -> list[str]:
        """Attempt to auto-fix broken authority references."""
        self._status("🔧 Auto-fixing broken references...")

        fixed: list[str] = []

        for file_path, authority in self.audit_result.broken_references:
            file_info = self.files.get(file_path)
            if not file_info:
                continue

            # Try to find similar files
            auth_filename = authority.split("/")[-1]
            similar_files = [f for f in self.files if auth_filename.lower() in f.lower()]

            if len(similar_files) == 1:
                # Found exact match (case insensitive)
                correct_path = similar_files[0]
                self._update_authority(file_info.path, correct_path)
                fixed.append(file_path)
                self._status(f"  ✓ Fixed: {file_path} -> {correct_path}")
            elif len(similar_files) > 1:
                # Multiple matches - pick the most likely
                # Prefer files in same directory structure
                auth_parts = authority.split("/")
                for similar in similar_files:
                    similar_parts = similar.split("/")
                    # Match directory structure
                    if auth_parts[:-1] == similar_parts[:-1]:
                        self._update_authority(file_info.path, similar)
                        fixed.append(file_path)
                        self._status(f"  ✓ Fixed: {file_path} -> {similar}")
                        break

        if fixed:
            self._status(f"✓ Auto-fixed {len(fixed)} broken references")
        else:
            self._status("ℹ️  No broken references could be auto-fixed")

        return fixed

    def _update_authority(self, file_path: str, new_authority: str) -> None:
        """Update Authority field in a file."""
        try:
            content = Path(file_path).read_text(encoding="utf-8")

            # Find and replace Authority field
            import re

            new_content = re.sub(
                r"(^Authority:\s*)([^\n]*)", rf"\g<1>{new_authority}", content, flags=re.MULTILINE
            )

            Path(file_path).write_text(new_content, encoding="utf-8")
        except (ImportError, re.error) as e:
            self._status(f"⚠️  Failed to update authority in {file_path}: {e}")

    def audit(self) -> AuditResult:
        """Run full authority audit."""
        result = AuditResult()

        # 1. Scan files
        self.scan_files()
        result.total_files = len(self.files)
        result.files_with_frontmatter = sum(1 for f in self.files.values() if f.has_frontmatter)
        result.files_with_authority = sum(1 for f in self.files.values() if f.has_authority)

        # 2. Build graph
        self.build_graph()

        # 3. Check missing authority
        result.missing_authority = [
            path
            for path, info in self.files.items()
            if info.has_frontmatter and not info.has_authority
        ]

        # 4. Check broken references
        for file_path, file_info in self.files.items():
            if file_info.has_authority:
                for authority in file_info.authority:
                    if self._is_reference_authority(authority) and authority.upper() != "SELF":
                        resolved = self._resolve_authority_path(authority, file_path)
                        if not resolved:
                            result.broken_references.append((file_path, authority))

        # 5. Detect circular dependencies
        result.circular_dependencies = self.detect_circular_dependencies()

        # 6. Find orphan nodes
        result.orphan_nodes = self.find_orphan_nodes()

        # 7. Build authority chains for all files
        for file_path in self.files:
            chain = self.trace_authority_chain(file_path)
            result.authority_chains[file_path] = chain

        # 8. Detect authority conflicts
        result.authority_conflicts = self.detect_authority_conflicts()

        # 9. Validate constraint propagation
        result.constraint_violations = self.validate_constraint_propagation()

        # Store result as instance variable for auto_fix
        self.audit_result = result

        return result


def print_result(result: AuditResult, format: str = "text", verbose: bool = False) -> None:
    """Print audit results in specified format."""

    if format == "text":
        _print_text_result(result, verbose)
    elif format == "tree":
        _print_tree_result(result, verbose)
    elif format == "json":
        import json

        click.echo(
            json.dumps(
                {
                    "total_files": result.total_files,
                    "files_with_frontmatter": result.files_with_frontmatter,
                    "files_with_authority": result.files_with_authority,
                    "missing_authority": result.missing_authority,
                    "broken_references": result.broken_references,
                    "circular_dependencies": result.circular_dependencies,
                    "orphan_nodes": result.orphan_nodes,
                    "authority_chains": result.authority_chains,
                    "authority_conflicts": result.authority_conflicts,
                    "constraint_violations": result.constraint_violations,
                    "graphviz_path": result.graphviz_path,
                },
                indent=2,
            )
        )


def _print_text_result(result: AuditResult, verbose: bool) -> None:
    """Print results in text format."""
    click.echo("\n" + "=" * 60)
    click.echo("📊 AUTHORITY AUDIT REPORT")
    click.echo("=" * 60)

    click.echo("\n📈 Statistics:")
    click.echo(f"  Total files: {result.total_files}")
    click.echo(f"  Files with frontmatter: {result.files_with_frontmatter}")
    click.echo(f"  Files with authority: {result.files_with_authority}")

    click.echo("\n❌ Issues:")

    if result.missing_authority:
        click.echo(f"\n  Missing authority ({len(result.missing_authority)}):")
        for path in result.missing_authority[:10]:
            click.echo(f"    - {path}")
        if len(result.missing_authority) > 10:
            click.echo(f"    ... and {len(result.missing_authority) - 10} more")

    if result.broken_references:
        click.echo(f"\n  Broken references ({len(result.broken_references)}):")
        for file_path, authority in result.broken_references[:10]:
            click.echo(f"    - {file_path} -> {authority}")
        if len(result.broken_references) > 10:
            click.echo(f"    ... and {len(result.broken_references) - 10} more")

    if result.circular_dependencies:
        click.echo(f"\n  Circular dependencies ({len(result.circular_dependencies)}):")
        for i, cycle in enumerate(result.circular_dependencies[:5], 1):
            click.echo(f"    {i}. {' -> '.join(cycle)}")
        if len(result.circular_dependencies) > 5:
            click.echo(f"    ... and {len(result.circular_dependencies) - 5} more")

    if result.orphan_nodes:
        click.echo(f"\n  Orphan nodes ({len(result.orphan_nodes)}):")
        for path in result.orphan_nodes[:10]:
            click.echo(f"    - {path}")
        if len(result.orphan_nodes) > 10:
            click.echo(f"    ... and {len(result.orphan_nodes) - 10} more")

    if result.authority_conflicts:
        click.echo(f"\n  Authority conflicts ({len(result.authority_conflicts)}):")
        for file_path, authorities in result.authority_conflicts[:10]:
            click.echo(f"    - {file_path}:")
            for auth in authorities:
                click.echo(f"        {auth}")
        if len(result.authority_conflicts) > 10:
            click.echo(f"    ... and {len(result.authority_conflicts) - 10} more")

    if result.constraint_violations:
        click.echo(f"\n  Constraint violations ({len(result.constraint_violations)}):")
        for file_path, constraint, reason in result.constraint_violations[:10]:
            click.echo(f"    - {file_path}: {reason}")
            click.echo(f"        Upstream constraint: {constraint}")
        if len(result.constraint_violations) > 10:
            click.echo(f"    ... and {len(result.constraint_violations) - 10} more")

    if result.graphviz_path:
        click.echo(f"\n📊 Graphviz visualization: {result.graphviz_path}")

    if not any(
        [
            result.missing_authority,
            result.broken_references,
            result.circular_dependencies,
            result.orphan_nodes,
            result.authority_conflicts,
            result.constraint_violations,
        ]
    ):
        click.echo("\n  ✅ No issues found!")

    if verbose:
        click.echo("\n📝 Authority chains:")
        for file_path, chain in sorted(result.authority_chains.items())[:20]:
            if len(chain) > 1:
                click.echo(f"\n  {file_path}:")
                for i, node in enumerate(chain):
                    indent = "    " + "  " * i
                    click.echo(f"{indent}└─ {node}")


def _print_tree_result(result: AuditResult, verbose: bool) -> None:
    """Print results in tree format."""
    click.echo("\n" + "=" * 60)
    click.echo("🌳 AUTHORITY TREE")
    click.echo("=" * 60)

    # Print orphan nodes first
    if result.orphan_nodes:
        click.echo("\n🏝️  Orphan Nodes (cannot trace to root):")
        for orphan in result.orphan_nodes:
            click.echo(f"  ⚠️  {orphan}")

    # Print authority chains for non-orphan nodes
    click.echo("\n📋 Authority Chains (non-orphan):")
    from collections import defaultdict

    # Group by root node
    chains_by_root: dict[str, list[str]] = defaultdict(list)
    for file_path, chain in result.authority_chains.items():
        if file_path not in result.orphan_nodes and len(chain) > 1:
            root = chain[-1] if chain else file_path
            chains_by_root[root].append(file_path)

    # Print trees for each root
    for root, files in sorted(chains_by_root.items())[:5]:
        click.echo(f"\n  Root: {root}")
        click.echo(f"  ({len(files)} files trace to this root)")
        for file_path in sorted(files)[:10]:
            chain = result.authority_chains.get(file_path, [])
            click.echo(f"\n    {file_path}:")
            for i, node in enumerate(reversed(chain)):
                indent = "      " + "  " * i
                icon = "🌳" if i == 0 else "├─"
                click.echo(f"{indent}{icon} {node.split('/')[-1]}")
            if len(files) > 10:
                click.echo(f"    ... and {len(files) - 10} more files")
            break  # Only show one chain per root for brevity


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Audit Authority fields in markdown files")
    parser.add_argument(
        "--format",
        choices=["text", "tree", "json"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument("--filter", help="Filter specific path or pattern")
    parser.add_argument("--verbose", action="store_true", help="Show detailed information")
    parser.add_argument("--fix", action="store_true", help="Auto-fix broken references")
    parser.add_argument("--graphviz", action="store_true", help="Generate Graphviz visualization")
    parser.add_argument(
        "--graphviz-output",
        default="authority_graph",
        help="Output path for Graphviz (default: authority_graph)",
    )
    parser.add_argument(
        "--conflicts", action="store_true", help="Detect and show authority conflicts"
    )
    parser.add_argument(
        "--constraints", action="store_true", help="Validate constraint propagation"
    )

    args = parser.parse_args()

    # Get root directory
    root_dir = os.environ.get("BOS_ROOT", os.getcwd())

    # Run audit
    auditor = AuthorityAuditor(root_dir)
    auditor.set_status_to_stderr(args.format == "json")
    result = auditor.audit()

    # Generate Graphviz if requested
    if args.graphviz:
        result.graphviz_path = auditor.generate_graphviz(args.graphviz_output)

    # Auto-fix broken references if requested
    if args.fix:
        fixed = auditor.auto_fix_broken_references()
        if fixed:
            auditor._status(f"\n🔧 Auto-fixed {len(fixed)} broken references")
            auditor._status("   Run audit again to see updated results")

    # Print results
    print_result(result, args.format, args.verbose)

    # Exit with error code if issues found
    has_issues = any(
        [
            result.missing_authority,
            result.broken_references,
            result.circular_dependencies,
            result.orphan_nodes,
            result.authority_conflicts,
            result.constraint_violations,
        ]
    )

    sys.exit(1 if has_issues else 0)


if __name__ == "__main__":
    main()
