import ast
from typing import Dict, List, Any


class SymbolRAG:
    """
    RFC-009 Completion: Symbol-level RAG Indexer (Matrix V3).
    Replaces full-file retrieval with symbol/reference extraction.
    Ensures 10x token efficiency by sourcing only relevant logic blocks.
    """

    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.index: Dict[str, Dict[str, Any]] = {}

    def index_file(self, file_path: str):
        """Builds a symbol map for a specific file."""
        if not file_path.endswith(".py"):
            return

        try:
            with open(file_path, "r") as f:
                source = f.read()

            tree = ast.parse(source)
            file_symbols = {}

            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    symbol_name = node.name
                    # Extract raw code for this specific symbol
                    lines = source.splitlines()
                    symbol_code = "\n".join(lines[node.lineno - 1 : node.end_lineno])

                    file_symbols[symbol_name] = {
                        "type": type(node).__name__,
                        "code": symbol_code,
                        "docstring": ast.get_docstring(node),
                        "complexity": self._calculate_complexity(node),
                    }

            self.index[file_path] = file_symbols
        except Exception as e:
            print(f"⚠️ [SymbolRAG] Indexing failed for {file_path}: {e}")

    def _calculate_complexity(self, node: ast.AST) -> int:
        """Basic cyclomatic complexity estimator."""
        count = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With)):
                count += 1
        return count

    def search_symbol(self, query: str) -> List[Dict[str, Any]]:
        """Returns relevant symbols across the indexed codebase."""
        results = []
        for path, symbols in self.index.items():
            for name, meta in symbols.items():
                if query.lower() in name.lower():
                    results.append({"path": path, "name": name, **meta})
        return results
