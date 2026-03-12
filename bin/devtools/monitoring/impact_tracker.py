#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for impact_tracker.py'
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
Impact tracking tool for SharedBrain B-OS.

This tool tracks the impact scope of file changes by analyzing:
1. Code references (imports, function calls, class usage)
2. Document references (links, path mentions in markdown)
3. Semantic references (similar code patterns)
4. Impact tree visualization

The impact diffusion metric quantifies how changes propagate:
    Impact_Diffusion = Σ (Reference_Depth × Semantic_Coupling)
"""

import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import click

# Try to import sentence-transformers for semantic analysis
try:
    from sentence_transformers import SentenceTransformer

    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False


@dataclass
class Reference:
    """Represents a reference from one file to another."""

    source_file: str
    target_file: str
    reference_type: str  # import, call, class, semantic, document
    line_number: int
    context: str
    confidence: float = 1.0

    def to_dict(self) -> dict:
        return {
            "source_file": self.source_file,
            "target_file": self.target_file,
            "reference_type": self.reference_type,
            "line_number": self.line_number,
            "context": self.context,
            "confidence": self.confidence,
        }


@dataclass
class ImpactNode:
    """Represents a node in the impact tree."""

    file_path: str
    file_type: str  # python, markdown, yaml, etc.
    impact_score: float
    references: list[Reference] = field(default_factory=list)
    children: list[ImpactNode] = field(default_factory=list)
    parent: ImpactNode | None = None

    def to_dict(self) -> dict:
        return {
            "file_path": self.file_path,
            "file_type": self.file_type,
            "impact_score": self.impact_score,
            "references": [r.to_dict() for r in self.references],
            "children": [c.to_dict() for c in self.children],
        }


class CodeReferenceScanner(ast.NodeVisitor):
    """AST visitor that tracks code references."""

    def __init__(self, source_file: str, source_code: str, module_map: dict[str, str]):
        self.source_file = source_file
        self.source_code = source_code
        self.lines = source_code.split("\n")
        self.module_map = module_map  # Maps module names to file paths
        self.references: list[Reference] = []

    def _get_context(self, node: ast.AST) -> str:
        """Get the source code context around the node."""
        line_num = getattr(node, "lineno", 1) - 1
        if 0 <= line_num < len(self.lines):
            return self.lines[line_num].strip()
        return ""

    def _resolve_import_path(self, module_name: str) -> str | None:
        """Resolve a module name to a file path."""
        # Check direct mapping
        if module_name in self.module_map:
            return self.module_map[module_name]

        # Try parent modules
        parts = module_name.split(".")
        for i in range(len(parts), 0, -1):
            parent = ".".join(parts[:i])
            if parent in self.module_map:
                return self.module_map[parent]

        return None

    def visit_Import(self, node: ast.Import) -> None:
        """Visit import statements."""
        for alias in node.names:
            target_file = self._resolve_import_path(alias.name)
            if target_file and target_file != self.source_file:
                reference = Reference(
                    source_file=self.source_file,
                    target_file=target_file,
                    reference_type="import",
                    line_number=getattr(node, "lineno", 0),
                    context=self._get_context(node),
                )
                self.references.append(reference)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        """Visit from ... import statements."""
        if node.module:
            target_file = self._resolve_import_path(node.module)
            if target_file and target_file != self.source_file:
                reference = Reference(
                    source_file=self.source_file,
                    target_file=target_file,
                    reference_type="import",
                    line_number=getattr(node, "lineno", 0),
                    context=self._get_context(node),
                )
                self.references.append(reference)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function calls to track usage."""
        # Check if this is a call to a function from an imported module
        if isinstance(node.func, ast.Attribute):
            # Could be module.function()
            if isinstance(node.func.value, ast.Name):
                module_name = node.func.value.id
                target_file = self._resolve_import_path(module_name)
                if target_file and target_file != self.source_file:
                    reference = Reference(
                        source_file=self.source_file,
                        target_file=target_file,
                        reference_type="call",
                        line_number=getattr(node, "lineno", 0),
                        context=self._get_context(node),
                    )
                    self.references.append(reference)
        elif isinstance(node.func, ast.Name):
            # Direct function call - check if it's from an import
            # This is simplified - in reality we'd need to track imports more carefully
            pass
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check for inheritance."""
        for base in node.bases:
            if isinstance(base, ast.Name):
                # Could be inheriting from an imported class
                target_file = self._resolve_import_path(base.id)
                if target_file and target_file != self.source_file:
                    reference = Reference(
                        source_file=self.source_file,
                        target_file=target_file,
                        reference_type="class",
                        line_number=getattr(node, "lineno", 0),
                        context=self._get_context(node),
                    )
                    self.references.append(reference)
        self.generic_visit(node)


class DocumentReferenceScanner:
    """Scanner for document references in markdown and text files."""

    # Patterns for finding references in documents
    REFERENCE_PATTERNS = [
        r"\[([^\]]+)\]\(([^)]+)\)",  # Markdown links
        r"`([^`]+\.py)`",  # Inline code references to Python files
        r"`([^`]+\.md)`",  # Inline code references to Markdown files
        r"`([^`]+\.yaml)`",  # Inline code references to YAML files
        r"(?<!\w)([a-zA-Z0-9_/-]+\.py)(?!\w)",  # Plain .py references
        r"(?<!\w)([a-zA-Z0-9_/-]+\.md)(?!\w)",  # Plain .md references
        r"(?<!\w)([a-zA-Z0-9_/-]+\.yaml)(?!\w)",  # Plain .yaml references
    ]

    def __init__(self, source_file: str, content: str, file_map: dict[str, str]):
        self.source_file = source_file
        self.content = content
        self.lines = content.split("\n")
        self.file_map = file_map
        self.references: list[Reference] = []

    def scan(self) -> list[Reference]:
        """Scan for references in the document."""
        for pattern in self.REFERENCE_PATTERNS:
            matches = re.finditer(pattern, self.content)
            for match in matches:
                # Extract the reference target
                if match.groups():
                    ref_target = match.group(2) if len(match.groups()) >= 2 else match.group(1)

                    # Try to resolve the reference
                    target_file = self._resolve_document_reference(ref_target)

                    if target_file and target_file != self.source_file:
                        # Find the line number
                        line_num = self.content[: match.start()].count("\n") + 1
                        context = (
                            self.lines[line_num - 1].strip() if line_num <= len(self.lines) else ""
                        )

                        reference = Reference(
                            source_file=self.source_file,
                            target_file=target_file,
                            reference_type="document",
                            line_number=line_num,
                            context=context,
                        )
                        self.references.append(reference)

        return self.references

    def _resolve_document_reference(self, ref: str) -> str | None:
        """Resolve a document reference to a file path."""
        # Remove protocol prefixes
        ref = re.sub(r"^(bos://|file://)", "", ref)

        # Direct file lookup
        if ref in self.file_map:
            return self.file_map[ref]

        # Try with common base paths
        for base_path in ["nucleus/", "organs/", "bin/", "docs/", "tests/"]:
            full_ref = base_path + ref
            if full_ref in self.file_map:
                return self.file_map[full_ref]

        # Try resolving relative paths
        source_dir = Path(self.source_file).parent
        resolved = (source_dir / ref).resolve()
        resolved_str = str(resolved).replace(str(Path.cwd()) + "/", "")
        if resolved_str in self.file_map:
            return self.file_map[resolved_str]

        return None


class SemanticReferenceScanner:
    """Scanner for semantic references using vector similarity."""

    def __init__(self, file_map: dict[str, str], threshold: float = 0.7):
        self.file_map = file_map
        self.threshold = threshold
        self.model = None

        if SEMANTIC_AVAILABLE:
            try:
                self.model = SentenceTransformer("all-MiniLM-L6-v2")
            except Exception as e:  # noqa: BLE001
                click.echo(f"Warning: Could not load semantic model: {e}", err=True)

    def is_available(self) -> bool:
        """Check if semantic analysis is available."""
        return self.model is not None

    def scan(self, source_file: str, source_code: str) -> list[Reference]:
        """Scan for semantic references using vector similarity."""
        if not self.is_available():
            return []

        references: list[Reference] = []

        try:
            # Encode the source code
            source_embedding = self.model.encode(source_code)

            # Find similar files
            for file_path, _file_content in self.file_map.items():
                if file_path == source_file:
                    continue

                # Only scan Python files for semantic similarity
                if not file_path.endswith(".py"):
                    continue

                try:
                    # Read the target file
                    target_path = Path(file_path)
                    if not target_path.exists():
                        continue

                    with open(target_path, encoding="utf-8") as f:
                        target_code = f.read()

                    # Compute similarity
                    target_embedding = self.model.encode(target_code)
                    similarity = float(self._cosine_similarity(source_embedding, target_embedding))

                    # If similarity is high enough, add as semantic reference
                    if similarity >= self.threshold:
                        reference = Reference(
                            source_file=source_file,
                            target_file=file_path,
                            reference_type="semantic",
                            line_number=0,
                            context=f"Semantic similarity: {similarity:.2f}",
                            confidence=similarity,
                        )
                        references.append(reference)

                except Exception:  # noqa: BLE001
                    continue

        except Exception as e:  # noqa: BLE001
            click.echo(f"Warning: Semantic analysis failed for {source_file}: {e}", err=True)

        return references

    def _cosine_similarity(self, a, b) -> float:
        """Compute cosine similarity between two vectors."""
        import numpy as np

        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


class ImpactTracker:
    """Main impact tracking engine."""

    def __init__(self, root_dir: Path, use_semantic: bool = False, semantic_threshold: float = 0.7):
        self.root_dir = root_dir
        self.use_semantic = use_semantic
        self.semantic_threshold = semantic_threshold

        # Build file maps
        self.file_map = self._build_file_map()  # relative -> absolute
        self.module_map = self._build_module_map()  # module name -> relative path

        # Initialize scanners
        self.semantic_scanner = None
        if use_semantic and SEMANTIC_AVAILABLE:
            self.semantic_scanner = SemanticReferenceScanner(self.file_map, semantic_threshold)

    def _build_file_map(self) -> dict[str, str]:
        """Build a mapping from file paths to their content for lookups."""
        file_map = {}

        # Scan all relevant files
        for ext in ["*.py", "*.md", "*.yaml", "*.yml", "*.json"]:
            for file_path in self.root_dir.rglob(ext):
                # Skip certain directories
                if any(
                    excl in str(file_path)
                    for excl in ["__pycache__", ".git", "node_modules", ".venv"]
                ):
                    continue

                rel_path = file_path.relative_to(self.root_dir)
                file_map[str(rel_path)] = str(file_path)

        return file_map

    def _build_module_map(self) -> dict[str, str]:
        """Build a mapping from Python module names to file paths.

        Priority order (following AGENTS.md sys.path injection pattern):
        1. nucleus/Z-Microkernel/organs/ (highest priority)
        2. nucleus/Z-Spore/init/
        3. nucleus/Z-Spore/archetypes/
        4. organs/ (lower priority)
        5. Other paths (lowest priority)
        """
        module_map = {}

        # Define priority tiers
        def get_priority(rel_path: str) -> int:
            if rel_path.startswith("nucleus/Z-Microkernel/organs/"):
                return 1
            elif rel_path.startswith("nucleus/Z-Spore/init/"):
                return 2
            elif rel_path.startswith("nucleus/Z-Spore/archetypes/"):
                return 3
            elif rel_path.startswith("organs/"):
                return 4
            else:
                return 5

        # Collect all candidates with their priorities
        candidates: list[tuple[str, str, int]] = []  # (module_name, file_path, priority)

        for rel_path, _abs_path in self.file_map.items():
            if not rel_path.endswith(".py"):
                continue

            # Skip test files
            if "test" in rel_path:
                continue

            # Convert file path to potential module names
            path_obj = Path(rel_path)

            # Remove .py extension
            module_path = str(path_obj.with_suffix(""))

            # Replace path separators with dots
            module_name = module_path.replace("/", ".")

            priority = get_priority(rel_path)
            candidates.append((module_name, rel_path, priority))

            # Also add the basename (for direct imports like "from base_membrane import")
            if path_obj.name != "__init__.py":
                candidates.append((path_obj.stem, rel_path, priority))
            else:
                # For __init__.py, add the parent directory as module name
                parent_module = str(path_obj.parent).replace("/", ".")
                if parent_module:
                    candidates.append((parent_module, rel_path, priority))

        # Sort by priority and build map (lower priority number wins)
        candidates.sort(key=lambda x: x[2])

        for module_name, file_path, _ in candidates:
            # Only add if not already present (lower priority already set it)
            if module_name not in module_map:
                module_map[module_name] = file_path

        return module_map

    def track_file_impact(self, target_file: str, max_depth: int = 3) -> ImpactNode:
        """Track the impact of changing a specific file."""
        # Normalize the target file path
        target_path = Path(target_file)
        if not target_path.is_absolute():
            target_path = self.root_dir / target_path

        if not target_path.exists():
            raise ValueError(f"File not found: {target_path}")

        rel_target = str(target_path.relative_to(self.root_dir))

        # Create the root node
        root = ImpactNode(
            file_path=rel_target,
            file_type=target_path.suffix[1:] if target_path.suffix else "unknown",
            impact_score=1.0,
        )

        # Build the impact tree
        self._build_impact_tree(root, max_depth, set())

        return root

    def _build_impact_tree(self, node: ImpactNode, max_depth: int, visited: set[str]) -> None:
        """Recursively build the impact tree."""
        if max_depth <= 0:
            return

        visited.add(node.file_path)

        # Find all files that reference this node
        referrers = self._find_referrers(node.file_path)

        for referrer in referrers:
            if referrer in visited:
                continue

            # Create child node
            child = ImpactNode(
                file_path=referrer,
                file_type=Path(referrer).suffix[1:] if Path(referrer).suffix else "unknown",
                impact_score=node.impact_score * 0.8,  # Decrease impact with depth
                parent=node,
            )

            # Get the references that led to this child
            references = self._get_references_between(referrer, node.file_path)
            child.references = references

            # Add to children
            node.children.append(child)

            # Recursively build
            self._build_impact_tree(child, max_depth - 1, visited.copy())

        # Remove from visited to allow other paths
        visited.remove(node.file_path)

    def _find_referrers(self, target_file: str) -> list[str]:
        """Find all files that reference the target file."""
        referrers = []

        for source_file, source_path in self.file_map.items():
            if source_file == target_file:
                continue

            source_path_obj = Path(source_path)
            if not source_path_obj.exists():
                continue

            try:
                with open(source_path_obj, encoding="utf-8") as f:
                    content = f.read()

                # Check based on file type
                if source_file.endswith(".py"):
                    # Use AST scanner
                    tree = ast.parse(content, filename=source_file)
                    scanner = CodeReferenceScanner(source_file, content, self.module_map)
                    scanner.visit(tree)

                    # Check if any references point to target
                    for ref in scanner.references:
                        if ref.target_file == target_file:
                            referrers.append(source_file)
                            break

                elif source_file.endswith(".md"):
                    # Use document scanner
                    doc_scanner = DocumentReferenceScanner(
                        source_file, content, self._file_to_rel_map()
                    )
                    references = doc_scanner.scan()

                    for ref in references:
                        if ref.target_file == target_file:
                            referrers.append(source_file)
                            break

            except Exception:  # noqa: BLE001
                continue

        return referrers

    def _get_references_between(self, source_file: str, target_file: str) -> list[Reference]:
        """Get all references from source_file to target_file."""
        references = []

        source_path = self.file_map.get(source_file)
        if not source_path:
            return references

        source_path_obj = Path(source_path)
        if not source_path_obj.exists():
            return references

        try:
            with open(source_path_obj, encoding="utf-8") as f:
                content = f.read()

            if source_file.endswith(".py"):
                tree = ast.parse(content, filename=source_file)
                scanner = CodeReferenceScanner(source_file, content, self.module_map)
                scanner.visit(tree)

                for ref in scanner.references:
                    if ref.target_file == target_file:
                        references.append(ref)

            elif source_file.endswith(".md"):
                doc_scanner = DocumentReferenceScanner(
                    source_file, content, self._file_to_rel_map()
                )
                for ref in doc_scanner.scan():
                    if ref.target_file == target_file:
                        references.append(ref)

        except Exception:  # noqa: BLE001
            pass

        return references

    def _file_to_rel_map(self) -> dict[str, str]:
        """Get a mapping of relative paths to full paths."""
        return dict(self.file_map)

    def calculate_impact_diffusion(self, root: ImpactNode) -> float:
        """Calculate the impact diffusion metric."""
        total = 0.0

        def dfs(node: ImpactNode, depth: int):
            nonlocal total

            # Count references and calculate impact
            for ref in node.references:
                semantic_weight = ref.confidence if ref.reference_type == "semantic" else 1.0
                total += depth * semantic_weight

            # Recurse
            for child in node.children:
                dfs(child, depth + 1)

        dfs(root, 0)
        return total


def print_impact_tree(node: ImpactNode, indent: int = 0, max_depth: int = 3) -> None:
    """Print the impact tree in a readable format."""
    if indent > max_depth:
        return

    prefix = "  " * indent
    score_emoji = "🔴" if node.impact_score > 0.8 else "🟡" if node.impact_score > 0.5 else "🟢"

    click.echo(f"{prefix}{score_emoji} {node.file_path} (score: {node.impact_score:.2f})")

    # Print references
    if node.references:
        ref_types = {}
        for ref in node.references:
            if ref.reference_type not in ref_types:
                ref_types[ref.reference_type] = 0
            ref_types[ref.reference_type] += 1

        ref_summary = ", ".join(f"{k}: {v}" for k, v in ref_types.items())
        click.echo(f"{prefix}  └─ References: {ref_summary}")

    # Print children
    for child in node.children:
        print_impact_tree(child, indent + 1, max_depth)


def print_impact_report(root: ImpactNode, diffusion: float) -> None:
    """Print a comprehensive impact report."""
    click.echo("\n" + "=" * 60)
    click.echo("IMPACT TRACKING REPORT")
    click.echo("=" * 60)

    click.echo(f"\nTarget File: {root.file_path}")
    click.echo(f"Impact Diffusion Score: {diffusion:.2f}")

    click.echo("\nImpact Tree:")
    click.echo("-" * 60)
    print_impact_tree(root)

    # Count total affected files
    def count_files(node: ImpactNode) -> int:
        total = 1  # Count this node
        for child in node.children:
            total += count_files(child)
        return total

    total_files = count_files(root) - 1  # Subtract root
    click.echo(f"\nTotal Affected Files: {total_files}")

    # Count by file type
    file_types = {}

    def count_by_type(node: ImpactNode):
        if node.file_type not in file_types:
            file_types[node.file_type] = 0
        file_types[node.file_type] += 1
        for child in node.children:
            count_by_type(child)

    count_by_type(root)
    click.echo("\nAffected Files by Type:")
    for ftype, count in sorted(file_types.items()):
        if ftype != root.file_type:  # Skip the root file type
            click.echo(f"  - {ftype}: {count}")


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Track the impact of file changes in SharedBrain B-OS"
    )
    parser.add_argument(
        "target_file", type=str, help="File to analyze impact for (relative or absolute path)"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Root directory of the project (default: current directory)",
    )
    parser.add_argument(
        "--max-depth", type=int, default=3, help="Maximum depth of impact tree (default: 3)"
    )
    parser.add_argument(
        "--semantic", action="store_true", help="Enable semantic analysis using vector similarity"
    )
    parser.add_argument(
        "--semantic-threshold",
        type=float,
        default=0.7,
        help="Semantic similarity threshold (default: 0.7)",
    )
    parser.add_argument(
        "--format", choices=["text", "json"], default="text", help="Output format (default: text)"
    )
    parser.add_argument("--output", type=Path, help="Write report to file instead of stdout")

    args = parser.parse_args()

    # Initialize tracker
    tracker = ImpactTracker(
        args.root,
        use_semantic=args.semantic,
        semantic_threshold=args.semantic_threshold,
    )

    # Track impact
    try:
        root = tracker.track_file_impact(args.target_file, args.max_depth)
        diffusion = tracker.calculate_impact_diffusion(root)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        return 1

    # Generate report
    if args.format == "json":
        report = {
            "target_file": root.file_path,
            "impact_diffusion": diffusion,
            "impact_tree": root.to_dict(),
        }

        output = json.dumps(report, indent=2)
    else:
        import io
        from contextlib import redirect_stdout

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            print_impact_report(root, diffusion)
        output = buffer.getvalue()

    # Write output
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        click.echo(f"Report written to {args.output}")
    else:
        click.echo(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
