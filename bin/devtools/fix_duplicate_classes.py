# Fix duplicate class definitions: remove the empty stub class that appears
# before the real implementation.
#
# Pattern:
#   class Foo(...):
#       (empty or just docstring opener)
#
#   class Foo(...):  # real implementation with content
#       ...
#
# We keep the real implementation and remove the stub.
import os
import re


def fix_file(path):
    try:
        src = open(path, encoding='utf-8').read()
    except Exception:
        return False, "read error"

    lines = src.split('\n')
    result_lines = []
    i = 0
    changed = False

    while i < len(lines):
        line = lines[i]
        # Check if this is a class definition
        m = re.match(r'^class (\w+)', line)
        if m:
            class_name = m.group(1)

            # Collect the body of this class (indented lines + blank lines)
            j = i + 1
            body_lines = []
            while j < len(lines):
                bline = lines[j]
                # End of class body: non-empty, non-indented, non-blank line
                if bline and not bline.startswith(' ') and not bline.startswith('\t'):
                    break
                body_lines.append(bline)
                j += 1

            # Check if next non-blank line is another class with the same name
            if j < len(lines):
                next_class_m = re.match(r'^class (\w+)', lines[j])
                if next_class_m and next_class_m.group(1) == class_name:
                    # Check if body is just empty / only a docstring opener
                    non_empty = [line for line in body_lines if line.strip() and line.strip() not in ('"""', "'''", '"""', "'''")]
                    if not non_empty:
                        # Stub detected - skip it, jump to real class
                        changed = True
                        i = j
                        continue

            result_lines.append(line)
            i += 1
        else:
            result_lines.append(line)
            i += 1

    if changed:
        new_src = '\n'.join(result_lines)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(new_src)
        return True, "fixed"
    return False, "no change"


if __name__ == '__main__':
    import sys
    dry_run = '--dry-run' in sys.argv

    fixed = []
    errors = []

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
    SKIP_DIRS = {'venv', '.git', '__pycache__', '07-memory', '.runtime', '.trash', '.worktrees',
                 '.aider.tags.cache.v4', 'node_modules'}

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.py'):
                continue
            p = os.path.join(root, f)
            if dry_run:
                try:
                    src = open(p, encoding='utf-8').read()
                    lines = src.split('\n')
                    for idx, line in enumerate(lines):
                        m = re.match(r'^class (\w+)', line)
                        if m:
                            class_name = m.group(1)
                            j = idx + 1
                            body_lines = []
                            while j < len(lines):
                                bline = lines[j]
                                if bline and not bline.startswith(' ') and not bline.startswith('\t'):
                                    break
                                body_lines.append(bline)
                                j += 1
                            if j < len(lines):
                                next_m = re.match(r'^class (\w+)', lines[j])
                                if next_m and next_m.group(1) == class_name:
                                    non_empty = [line for line in body_lines if line.strip() and line.strip() not in ('"""', "'''")]
                                    if not non_empty:
                                        fixed.append((p, idx + 1, class_name))
                                        break
                except Exception:
                    pass
            else:
                ok, reason = fix_file(p)
                if ok:
                    fixed.append(p)
                elif reason == "read error":
                    errors.append(p)

    if dry_run:
        print(f"Would fix {len(fixed)} files:")
        for p, lineno, name in fixed[:50]:
            print(f"  {p}:{lineno} class {name}")
    else:
        print(f"Fixed {len(fixed)} files:")
        for p in fixed[:50]:
            print(f"  {p}")
        if len(fixed) > 50:
            print(f"  ... and {len(fixed) - 50} more")
        print(f"Errors: {len(errors)}")
