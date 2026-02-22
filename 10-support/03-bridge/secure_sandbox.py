import ast
import sys
from typing import Any, Dict, List, Set

class SecurityViolation(Exception):
    """Raised when a security policy is violated in the sandbox."""
    pass

class SecureASTValidator(ast.NodeVisitor):
    """
    Validates that a Python script only uses safe constructs.
    """
    def __init__(self):
        # Allow basic arithmetic, assignments, function calls, and control flow
        self.allowed_nodes: Set[type] = {
            ast.Module, ast.Expr, ast.Call, ast.Attribute, ast.Constant,
            ast.Assign, ast.Name, ast.Load, ast.Store, ast.Dict, ast.List,
            ast.BinOp, ast.UnaryOp, ast.Compare, ast.BoolOp, ast.If, 
            ast.Subscript, ast.keyword, ast.Tuple, ast.AugAssign, ast.Pass
        }
        self.blocked_names: Set[str] = {
            "exec", "eval", "getattr", "setattr", "delattr", 
            "importlib", "open", "compile", "globals", "locals"
        }

    def visit(self, node: ast.AST):
        if type(node) not in self.allowed_nodes:
            raise SecurityViolation(f"Operation type {type(node).__name__} is prohibited.")
        super().visit(node)

    def visit_Import(self, node: ast.Import):
        raise SecurityViolation("Import operations are strictly prohibited.")

    def visit_ImportFrom(self, node: ast.ImportFrom):
        raise SecurityViolation("Import operations are strictly prohibited.")

    def visit_Name(self, node: ast.Name):
        if node.id in self.blocked_names:
            raise SecurityViolation(f"Access to function '{node.id}' is prohibited.")
        if node.id.startswith("__"):
            raise SecurityViolation("Dunder names are prohibited.")
        super().generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute):
        if node.attr.startswith("__"):
            raise SecurityViolation("Dunder attribute access is prohibited.")
        super().generic_visit(node)

class SecureSandbox:
    """
    Executes Python scripts in a restricted environment.
    """
    def __init__(self, exposed_globals: Dict[str, Any]):
        self.exposed_globals = exposed_globals
        self.validator = SecureASTValidator()

    def execute(self, script: str) -> Dict[str, Any]:
        try:
            tree = ast.parse(script)
            self.validator.visit(tree)
            
            safe_builtins = {
                "len": len, "range": range, "dict": dict, "list": list,
                "int": int, "str": str, "float": float, "bool": bool,
                "enumerate": enumerate, "sum": sum, "min": min, "max": max
            }
            
            exec_context = {
                "__builtins__": safe_builtins,
                **self.exposed_globals
            }
            
            local_vars = {}
            exec(compile(tree, filename="<agent_script>", mode="exec"), exec_context, local_vars)
            
            return {"status": "success", "locals": local_vars}
            
        except SecurityViolation as e:
            return {"status": "violation", "message": str(e)}
        except Exception as e:
            return {"status": "error", "message": f"{type(e).__name__}: {str(e)}"}

if __name__ == "__main__":
    # Smoke test
    sandbox = SecureSandbox({"brain": {"test": lambda: "ok"}})
    print(sandbox.execute("x = 1 + 1\nres = brain['test']()"))
    print(sandbox.execute("import os"))
    print(sandbox.execute("brain.__class__"))
