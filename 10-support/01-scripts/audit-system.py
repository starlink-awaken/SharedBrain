import os
import yaml
import re

# Configuration
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
REQUIRED_FIELDS = ["Type", "Status", "Owner", "Authority", "Created", "Layer", "Constraint"]


def audit_file(file_path):
    issues = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check Frontmatter
        if not content.startswith("---"):
            issues.append("Missing Frontmatter")
        else:
            try:
                parts = content.split("---", 2)
                if len(parts) < 3:
                    issues.append("Malformed Frontmatter")
                else:
                    fm = yaml.safe_load(parts[1])
                    if not fm:
                        issues.append("Empty Frontmatter")
                    else:
                        for field in REQUIRED_FIELDS:
                            if field not in fm:
                                issues.append(f"Missing field: {field}")
            except Exception as e:
                issues.append(f"YAML Error: {str(e)}")

        # Check H1
        if not re.search(r"^#\s+.+$", content, re.MULTILINE):
            issues.append("Missing H1 Header")

    except Exception as e:
        issues.append(f"Read Error: {str(e)}")

    return issues


def main():
    print(f"Auditing {ROOT_DIR}...")
    report = {}

    for root, dirs, files in os.walk(ROOT_DIR):
        if "09-output/02-archive" in root or ".git" in root or "node_modules" in root:
            continue

        for file in files:
            if file.endswith(".md"):
                path = os.path.join(root, file)
                issues = audit_file(path)
                if issues:
                    rel_path = os.path.relpath(path, ROOT_DIR)
                    report[rel_path] = issues

    # Output Report
    with open(os.path.join(ROOT_DIR, "09-output/01-09-output/01-reports/20260216-audit-report.md"), "w") as f:
        f.write("# System Audit Report (Pre-Evolution)\n\n")
        f.write(f"**Date**: 2026-02-16\n")
        f.write(f"**Total Issues**: {len(report)}\n\n")

        for path, issues in report.items():
            f.write(f"### {path}\n")
            for issue in issues:
                f.write(f"- {issue}\n")
            f.write("\n")

    print(f"Audit complete. Found issues in {len(report)} files.")


if __name__ == "__main__":
    main()
