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
# Audit Docs ≡ Module
# 内涵 ≝ {Audit, Docs}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, AuditDocs)}
# 功能 ⊢ {Audit_Docs, Init_Audit, Validate_Docs}
# =============================================================================

import ast
import os
import sys


def check_docstrings(file_path):
    with open(file_path, encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=file_path)
        except SyntaxError:
            return []

    missing = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            if not ast.get_docstring(node):
                missing.append(f"{file_path} - Class: {node.name}")
            for item in node.body:
                if isinstance(
                    item, (ast.FunctionDef, ast.AsyncFunctionDef)
                ) and not item.name.startswith("_"):
                    if not ast.get_docstring(item):
                        missing.append(f"{file_path} - Method: {node.name}.{item.name}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith(
            "_"
        ):
            if not ast.get_docstring(node):
                missing.append(f"{file_path} - Function: {node.name}")

    return missing


def main():
    target_dir = "organs"
    all_missing = []
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.endswith(".py") and not file.startswith("__") and not file.endswith(".pyi"):
                full_path = os.path.join(root, file)
                missing = check_docstrings(full_path)
                all_missing.extend(missing)

    for m in all_missing:
        print(m)

    print(f"\nTotal missing docstrings: {len(all_missing)}")
    if len(all_missing) > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
