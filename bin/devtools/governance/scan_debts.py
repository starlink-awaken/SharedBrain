#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scan Debts ≡ Module
# 内涵 ≝ {Scan, Debts}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ScanDebts)}
# 功能 ⊢ {Scan_Debts, Init_Scan, Validate_Debts}
# =============================================================================

"""
Grand Cleanup Debt Scanner
扫描全域代码中的 Mock、TODO、Stub 及模拟逻辑。
"""

import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class DebtFound:
    file_path: str
    line_number: int
    category: str  # MOCK, TODO, STUB, FAKE
    content: str
    context: str


class DebtScanner:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.debts: list[DebtFound] = []

        # 扫描模式
        self.patterns = {
            "TODO": re.compile(r"TODO[:\s].*", re.IGNORECASE),
            "FIXME": re.compile(r"FIXME[:\s].*", re.IGNORECASE),
            "MOCK": re.compile(r"mock.*", re.IGNORECASE),
            "STUB": re.compile(r"stub.*", re.IGNORECASE),
            "FAKE": re.compile(r"fake.*", re.IGNORECASE),
            "SIMULATE": re.compile(r"simulat.*", re.IGNORECASE),
        }

        # 排除目录
        self.exclude_dirs = {
            ".git",
            ".venv",
            "__pycache__",
            ".mypy_cache",
            ".pytest_cache",
            ".runtime",
            "node_modules",
        }
        self.exclude_files = {"scan_debts.py", "debt_prioritizer.py"}

    def scan(self):
        print("🚀 Starting focused system audit in nucleus/ and organs/...")
        for target in ["nucleus", "organs"]:
            target_path = self.root_dir / target
            if not target_path.exists():
                continue

            for root, dirs, files in os.walk(target_path):
                dirs[:] = [
                    d for d in dirs if d not in self.exclude_dirs and "test" not in d.lower()
                ]

                for file in files:
                    if (
                        file.endswith(".py")
                        and "test_" not in file.lower()
                        and file not in self.exclude_files
                    ):
                        self._scan_file(Path(root) / file)

        print(f"✅ Scan complete. Found {len(self.debts)} debt entries in implementation.")

    def _scan_file(self, file_path: Path):
        try:
            with open(file_path, encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            for i, line in enumerate(lines):
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):  # Simple comment skip for some logic
                    pass

                for cat, pattern in self.patterns.items():
                    if pattern.search(line):
                        # Avoid matching some obvious false positives
                        if "unittest.mock" in line or "pytest.mock" in line:
                            continue

                        context = "".join(lines[max(0, i - 2) : min(len(lines), i + 3)])
                        self.debts.append(
                            DebtFound(
                                file_path=str(file_path.relative_to(self.root_dir)),
                                line_number=i + 1,
                                category=cat,
                                content=stripped,
                                context=context,
                            )
                        )
                        break  # One match per line is enough
        except OSError as e:
            print(f"⚠️ Failed to scan {file_path}: {e}")

    def export_report(self, output_path: str):
        report = {
            "summary": {"total_count": len(self.debts), "by_category": {}},
            "entries": [asdict(d) for d in self.debts],
        }

        for d in self.debts:
            report["summary"]["by_category"][d.category] = (
                report["summary"]["by_category"].get(d.category, 0) + 1
            )

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"📊 Report exported to {output_path}")


if __name__ == "__main__":
    scanner = DebtScanner(".")
    scanner.scan()
    scanner.export_report("debt_audit_report.json")
