#!/usr/bin/env python3
"""
Mass print() → logger/click.echo transformation script.
Run from /Volumes/Work/Workspace/SharedBrain
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent

MODIFIED: list[str] = []
SKIPPED: list[str] = []
ERRORS: list[str] = []

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")

def write(p: Path, content: str) -> None:
    p.write_text(content, encoding="utf-8")

def ensure_logger(content: str) -> str:
    """Ensure `import logging` and `_log = logging.getLogger(__name__)` are present."""
    has_import = bool(re.search(r'^import logging\s*$', content, re.MULTILINE))
    has_log = bool(re.search(r'^_log\s*=\s*logging\.getLogger', content, re.MULTILINE))

    if not has_import:
        # Insert after the first block of imports or after module docstring
        # Find the first non-docstring, non-comment, non-blank line
        lines = content.split('\n')
        insert_at = 0
        in_docstring = False
        docstring_char = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            # track docstrings
            if not in_docstring and (stripped.startswith('"""') or stripped.startswith("'''")):
                docstring_char = stripped[:3]
                if stripped.count(docstring_char) >= 2:  # single-line docstring
                    continue
                in_docstring = True
                continue
            if in_docstring:
                if docstring_char in stripped:
                    in_docstring = False
                continue
            # Only count top-level imports (no indentation)
            if line and line[0] != ' ' and line[0] != '\t':
                if stripped.startswith('import ') or stripped.startswith('from '):
                    insert_at = i + 1
                elif stripped and not stripped.startswith('#') and insert_at > 0:
                    break
        if insert_at == 0:
            insert_at = 1
        lines.insert(insert_at, 'import logging')
        content = '\n'.join(lines)

    if not has_log:
        # Find existing logger variable name to avoid conflicts
        existing_logger = re.search(r'^(logger|log)\s*=\s*logging\.getLogger', content, re.MULTILINE)
        if existing_logger:
            # Use existing variable, just add _log alias
            pass  # will use existing variable name
        else:
            # Add _log after import logging
            content = re.sub(
                r'(^import logging\s*\n)',
                r'\1_log = logging.getLogger(__name__)\n',
                content,
                count=1,
                flags=re.MULTILINE,
            )
    return content


def get_logger_var(content: str) -> str:
    """Return the logger variable name used in this file."""
    for pattern in [r'^(_log)\s*=\s*logging\.getLogger', r'^(logger)\s*=\s*logging\.getLogger', r'^(log)\s*=\s*logging\.getLogger']:
        m = re.search(pattern, content, re.MULTILINE)
        if m:
            return m.group(1)
    return '_log'


def classify_message(msg: str) -> str:
    """Heuristically classify log level from message content."""
    low = msg.lower()
    if any(k in low for k in ['error', 'fail', 'failed', 'exception', 'traceback', 'critical', '❌', 'err']):
        return 'error'
    if any(k in low for k in ['warn', 'warning', '⚠️', '⚠', 'caution']):
        return 'warning'
    if any(k in low for k in ['debug', 'trace', 'dump']):
        return 'debug'
    return 'info'


def convert_fstring_to_percent(msg: str) -> str:
    """Convert f"...{var}..." to "...%s...", [var] for logging.
    Returns (fmt_string, args_list_str) or just the original if too complex.
    """
    # Simple cases: f"text {var}" → "text %s", var
    if not (msg.startswith('f"') or msg.startswith("f'")):
        return msg, ''
    
    # Strip the f prefix to get the string
    inner = msg[2:-1]  # remove f" and "
    
    # Find all {expr} patterns
    vars_found = []
    result = ''
    i = 0
    while i < len(inner):
        if inner[i] == '{':
            # Find matching }
            depth = 1
            j = i + 1
            while j < len(inner) and depth > 0:
                if inner[j] == '{':
                    depth += 1
                elif inner[j] == '}':
                    depth -= 1
                j += 1
            expr = inner[i+1:j-1]
            # Handle format specs like {val:.2f}
            if ':' in expr:
                var_part = expr.split(':')[0]
                fmt_spec = expr.split(':', 1)[1]
                # Just use %s for now - format spec handling is complex
                vars_found.append(var_part)
                result += '%s'
            else:
                vars_found.append(expr)
                result += '%s'
            i = j
        elif inner[i] == '\\':
            result += inner[i:i+2]
            i += 2
        else:
            result += inner[i]
            i += 1
    
    quote_char = msg[1]  # ' or "
    fmt = f'{quote_char}{result}{quote_char}'
    args = ', '.join(vars_found) if vars_found else ''
    return fmt, args


# ─────────────────────────────────────────────────────────────────────────────
# Phase 1: Transform organs/ and nucleus/ production files
# ─────────────────────────────────────────────────────────────────────────────

def transform_production_file(path: Path) -> bool:
    """Replace print() calls with _log.xxx() in production modules."""
    original = read(path)
    content = original

    # Skip if no print calls (after filtering docstrings roughly)
    if 'print(' not in content:
        return False

    # Check if prints are only in docstrings (rough check)
    # Parse AST to find actual print calls
    try:
        tree = ast.parse(content)
    except SyntaxError:
        ERRORS.append(f"SyntaxError: {path}")
        return False

    # Find line numbers with actual print() calls (not in docstrings/comments)
    print_lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Name) and call.func.id == 'print':
                print_lines.add(node.lineno)

    if not print_lines:
        return False

    # Ensure logger is set up
    content = ensure_logger(content)
    log_var = get_logger_var(content)

    lines = content.split('\n')
    new_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        line_num = i + 1  # 1-based

        # Check if this line contains a print call (may span multiple lines)
        if line_num in print_lines or (i > 0 and any(line_num == ln for ln in print_lines)):
            stripped = line.lstrip()
            indent = line[:len(line) - len(stripped)]

            # Collect the full print statement (may be multi-line)
            full_stmt = line
            j = i + 1
            # Check if the statement continues (unbalanced parens)
            open_count = full_stmt.count('(') - full_stmt.count(')')
            while open_count > 0 and j < len(lines):
                full_stmt += '\n' + lines[j]
                open_count = full_stmt.count('(') - full_stmt.count(')')
                j += 1

            # Extract the print argument
            # Match: print( ... )
            m = re.match(r'^(\s*)print\((.*)\)\s*$', full_stmt, re.DOTALL)
            if m:
                inner_content = m.group(2).strip()

                if not inner_content:
                    # bare print() → remove (it's just a newline separator)
                    new_lines.append(f'{indent}# (blank line removed)')
                    i = j
                    continue

                # Determine log level
                level = classify_message(inner_content)

                # Convert f-string to % style if possible
                if inner_content.startswith('f"') or inner_content.startswith("f'"):
                    fmt, args = convert_fstring_to_percent(inner_content)
                    if args:
                        new_lines.append(f'{indent}{log_var}.{level}({fmt}, {args})')
                    else:
                        new_lines.append(f'{indent}{log_var}.{level}({fmt})')
                else:
                    # Regular string or expression
                    new_lines.append(f'{indent}{log_var}.{level}({inner_content})')

                i = j
                continue
            else:
                # Complex multi-arg print or couldn't parse
                new_lines.append(line)
        else:
            new_lines.append(line)
        i += 1

    new_content = '\n'.join(new_lines)
    if new_content != original:
        write(path, new_content)
        return True
    return False


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2: Transform bin/ CLI files (click.echo)
# ─────────────────────────────────────────────────────────────────────────────

def transform_cli_file(path: Path) -> bool:
    """Replace print() with click.echo() in CLI files."""
    original = read(path)
    content = original

    if 'print(' not in content:
        return False

    try:
        tree = ast.parse(content)
    except SyntaxError:
        ERRORS.append(f"SyntaxError: {path}")
        return False

    print_lines: dict[int, ast.Call] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Name) and call.func.id == 'print':
                print_lines[node.lineno] = call

    if not print_lines:
        return False

    # Ensure click is imported
    has_click = bool(re.search(r'^import click\s*$|^from click import', content, re.MULTILINE))
    if not has_click:
        # Add after top-level imports only (indentation == 0), handling multi-line imports
        lines_list = content.split('\n')
        insert_at = 0
        in_multiline = False
        for idx, line in enumerate(lines_list):
            s = line.strip()
            if in_multiline:
                # Still inside a multi-line import
                if ')' in line:
                    in_multiline = False
                    insert_at = idx + 1
                continue
            # Only count top-level imports (no indentation)
            if line and line[0] != ' ' and line[0] != '\t':
                if s.startswith('import ') or s.startswith('from '):
                    # Check if this is a multi-line import
                    if '(' in line and ')' not in line:
                        in_multiline = True
                        insert_at = idx  # will update when we find the closing )
                    else:
                        insert_at = idx + 1
        if insert_at == 0:
            insert_at = 1
        lines_list.insert(insert_at, 'import click')
        content = '\n'.join(lines_list)

    # Now do line-by-line replacement
    lines = content.split('\n')
    new_lines = []
    i = 0

    # Recalculate print_lines with new content (click import added)
    try:
        tree2 = ast.parse(content)
    except SyntaxError:
        ERRORS.append(f"SyntaxError after click insert: {path}")
        return False

    print_lines2: set[int] = set()
    print_stderr_lines: set[int] = set()
    for node in ast.walk(tree2):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Name) and call.func.id == 'print':
                # Check for file=sys.stderr
                is_stderr = False
                for kw in call.keywords:
                    if kw.arg == 'file':
                        is_stderr = True
                print_lines2.add(node.lineno)
                if is_stderr:
                    print_stderr_lines.add(node.lineno)

    while i < len(lines):
        line = lines[i]
        line_num = i + 1

        if line_num in print_lines2:
            stripped = line.lstrip()
            indent = line[:len(line) - len(stripped)]

            # Collect full statement
            full_stmt = line
            j = i + 1
            open_count = full_stmt.count('(') - full_stmt.count(')')
            while open_count > 0 and j < len(lines):
                full_stmt += '\n' + lines[j]
                open_count = full_stmt.count('(') - full_stmt.count(')')
                j += 1

            # Match print(...)
            m = re.match(r'^(\s*)print\((.*)\)\s*$', full_stmt, re.DOTALL)
            if m:
                inner = m.group(2).strip()

                if not inner:
                    new_lines.append(f'{indent}click.echo()')
                    i = j
                    continue

                # Handle file=sys.stderr
                if 'file=sys.stderr' in inner:
                    # Remove file=sys.stderr kwarg and add err=True
                    inner_clean = re.sub(r',?\s*file\s*=\s*sys\.stderr\s*,?', '', inner).strip().rstrip(',')
                    if inner_clean:
                        new_lines.append(f'{indent}click.echo({inner_clean}, err=True)')
                    else:
                        new_lines.append(f'{indent}click.echo(err=True)')
                    i = j
                    continue

                # Handle multi-arg print("a", "b") → click.echo(f"a b")
                # Simple heuristic: if inner has a top-level comma not in brackets
                args = split_top_level_args(inner)
                if len(args) > 1:
                    # Check for sep= or end= kwargs
                    positional = [a for a in args if '=' not in a or a.startswith('"') or a.startswith("'") or a.startswith('f')]
                    kwargs_raw = [a for a in args if '=' in a and not (a.startswith('"') or a.startswith("'") or a.startswith('f'))]

                    sep = ' '
                    end_kw = None
                    other_kwargs = []
                    for kw in kwargs_raw:
                        if kw.startswith('sep='):
                            sep_val = kw[4:].strip().strip('"\'')
                            sep = sep_val
                        elif kw.startswith('end='):
                            end_kw = kw
                        elif kw.startswith('file='):
                            pass  # handled above
                        else:
                            other_kwargs.append(kw)

                    if len(positional) == 1:
                        arg = positional[0]
                        new_lines.append(f'{indent}click.echo({arg})')
                    else:
                        # Multiple positional: join with sep
                        joined = f'"{sep}".join(str(x) for x in [{", ".join(positional)}])'
                        new_lines.append(f'{indent}click.echo({joined})')
                else:
                    new_lines.append(f'{indent}click.echo({inner})')

                i = j
                continue
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
        i += 1

    new_content = '\n'.join(new_lines)
    if new_content != original:
        write(path, new_content)
        return True
    return False


def split_top_level_args(s: str) -> list[str]:
    """Split by top-level commas (not inside brackets/quotes)."""
    args = []
    depth = 0
    in_str = None
    current = ''
    i = 0
    while i < len(s):
        c = s[i]
        if in_str:
            current += c
            if c == in_str and (i == 0 or s[i-1] != '\\'):
                in_str = None
        elif c in ('"', "'"):
            in_str = c
            current += c
        elif c in ('(', '[', '{'):
            depth += 1
            current += c
        elif c in (')', ']', '}'):
            depth -= 1
            current += c
        elif c == ',' and depth == 0:
            args.append(current.strip())
            current = ''
        else:
            current += c
        i += 1
    if current.strip():
        args.append(current.strip())
    return args


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

SKIP_PATTERNS = [
    '.runtime', 'demos/', 'demo.py', 'verify_maturity', 'run_tests',
    '/test_', '_test.py', '__pycache__', 'docs/', 'examples/',
    # These use stdout as protocol - DO NOT CONVERT
    'nucleus/interfaces/_plugin_runner.py',
    # This print is in a docstring
    'nucleus/interfaces/worker_context.py',
]

def should_skip(path: Path) -> bool:
    if not path.is_file():  # skip broken symlinks / non-files
        return True
    path_str = str(path)
    return any(pat in path_str for pat in SKIP_PATTERNS)


def main():
    print("=" * 60)
    print("Phase 1: Production files (organs/ + nucleus/)")
    print("=" * 60)

    prod_dirs = [
        ROOT / 'organs' / 'D-Economy' / 'organs',
        ROOT / 'organs' / 'D-Excretion' / 'organs',
        ROOT / 'organs' / 'D-Execution' / 'organs',
        ROOT / 'organs' / 'D-Execution' / 'migrations',
        ROOT / 'organs' / 'D-Gateway' / 'mcp_server',
        ROOT / 'organs' / 'D-Memory' / 'organs',
        ROOT / 'organs' / 'D-Memory' / 'migrations',
        ROOT / 'nucleus' / 'Z-Microkernel',
        ROOT / 'nucleus' / 'Z-Spore',
        ROOT / 'nucleus' / 'interfaces',
    ]

    modified_prod = 0
    for d in prod_dirs:
        if not d.exists():
            continue
        for py_file in sorted(d.rglob('*.py')):
            if should_skip(py_file):
                continue
            try:
                if transform_production_file(py_file):
                    print(f"  ✅ {py_file.relative_to(ROOT)}")
                    MODIFIED.append(str(py_file.relative_to(ROOT)))
                    modified_prod += 1
            except Exception as e:
                print(f"  ❌ ERROR {py_file.relative_to(ROOT)}: {e}")
                ERRORS.append(f"{py_file.relative_to(ROOT)}: {e}")

    print(f"\nModified {modified_prod} production files")

    print()
    print("=" * 60)
    print("Phase 2: CLI files (bin/)")
    print("=" * 60)

    cli_dirs = [
        ROOT / 'bin' / 'bos_cli',
        ROOT / 'bin' / 'devtools',
        ROOT / 'bin' / 'ops',
    ]

    modified_cli = 0
    for d in cli_dirs:
        if not d.exists():
            continue
        for py_file in sorted(d.rglob('*.py')):
            if should_skip(py_file):
                continue
            try:
                if transform_cli_file(py_file):
                    print(f"  ✅ {py_file.relative_to(ROOT)}")
                    MODIFIED.append(str(py_file.relative_to(ROOT)))
                    modified_cli += 1
            except Exception as e:
                print(f"  ❌ ERROR {py_file.relative_to(ROOT)}: {e}")
                ERRORS.append(f"{py_file.relative_to(ROOT)}: {e}")

    print(f"\nModified {modified_cli} CLI files")

    print()
    print("=" * 60)
    print(f"TOTAL modified: {modified_prod + modified_cli}")
    print(f"ERRORS: {len(ERRORS)}")
    if ERRORS:
        for e in ERRORS:
            print(f"  ❌ {e}")


if __name__ == '__main__':
    main()
