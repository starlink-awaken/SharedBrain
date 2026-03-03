"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/organs/structural_merger.py'
Tags:
- auto-metadata
---
"""

"""
D-Execution: Structural Merger
Provides AST-aware Safe File Merging to prevent git-style text conflicts
from breaking Python syntax when multiple agents edit the same file.
"""
import logging

try:
    import tree_sitter
    import tree_sitter_python
except ImportError:
    tree_sitter = None

logger = logging.getLogger("bos.execution.merger")


class MergeConflictError(Exception):
    pass


class StructuralMerger:
    def __init__(self):
        self.parser = None
        if tree_sitter:
            try:
                # Setup the tree-sitter parser for Python
                self.parser = tree_sitter.Parser()
                self.parser.set_language(
                    tree_sitter.Language(tree_sitter_python.language(), "python")
                )
            except Exception as e:
                logger.error(f"Failed to initialize tree-sitter: {e}")

    def _get_top_level_nodes(self, source_code: bytes) -> dict:
        """Parses source code and extracts top-level functions and classes by name."""
        if not self.parser:
            return {}

        tree = self.parser.parse(source_code)
        nodes = {}

        for child in tree.root_node.children:
            if child.type in ["function_definition", "class_definition"]:
                # Find the identifier node (name of the function/class)
                for sub in child.children:
                    if sub.type == "identifier":
                        name = source_code[sub.start_byte : sub.end_byte].decode("utf8")
                        nodes[name] = {
                            "type": child.type,
                            "content": source_code[child.start_byte : child.end_byte].decode(
                                "utf8"
                            ),
                            "start_row": child.start_point[0],
                            "end_row": child.end_point[0],
                        }
                        break
        return nodes

    def merge_python_files(self, base_code: str, agent_a_code: str, agent_b_code: str) -> str:
        """
        Attempts to perform a 3-way structural merge on Python code.
        If Agent A and Agent B modify *different* functions, it succeeds perfectly.
        If they modify the *same* function, it throws a MergeConflictError.
        """
        if not self.parser:
            logger.warning(
                "Tree-sitter not available. Falling back to naive replacement (Agent B wins)."
            )
            return agent_b_code

        base_nodes = self._get_top_level_nodes(base_code.encode("utf8"))
        a_nodes = self._get_top_level_nodes(agent_a_code.encode("utf8"))
        b_nodes = self._get_top_level_nodes(agent_b_code.encode("utf8"))

        # We will build the merged file structurally
        merged_nodes = {}

        # Collect all unique node names across all three versions
        all_names = set(base_nodes.keys()) | set(a_nodes.keys()) | set(b_nodes.keys())

        for name in all_names:
            base_content = base_nodes.get(name, {}).get("content")
            a_content = a_nodes.get(name, {}).get("content")
            b_content = b_nodes.get(name, {}).get("content")

            # Case 1: Nobody changed it
            if a_content == base_content and b_content == base_content:
                if base_content:
                    merged_nodes[name] = base_content
                continue

            # Case 2: Only A changed or added it
            if a_content != base_content and b_content == base_content:
                if a_content:
                    merged_nodes[name] = a_content
                continue

            # Case 3: Only B changed or added it
            if b_content != base_content and a_content == base_content:
                if b_content:
                    merged_nodes[name] = b_content
                continue

            # Case 4: BOTH A and B changed it!
            if a_content != base_content and b_content != base_content:
                if a_content == b_content:
                    # They made the exact same change
                    merged_nodes[name] = a_content
                else:
                    # AST CONFLICT!
                    raise MergeConflictError(
                        f"AST Structural Conflict detected in top-level definition: '{name}'"
                    )

        # Reconstruct the file (very simple concat for prototype, in reality we'd preserve imports and spacing)
        # We grab anything that isn't a function/class from the base file (imports, globals)
        base_lines = base_code.split("\n")
        header_lines = []
        for line in base_lines:
            if line.startswith("def ") or line.startswith("class "):
                break
            header_lines.append(line)

        final_code = "\n".join(header_lines) + "\n\n"
        for _name, content in merged_nodes.items():
            final_code += content + "\n\n"

        return final_code.strip() + "\n"


# Singleton
global_merger = StructuralMerger()
