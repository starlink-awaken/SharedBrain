#!/usr/bin/env python3
"""
Terminology Consistency Checker for SharedBrain.

This script checks all markdown files for consistent use of terminology
as defined in 04-governance/03-standards/terminology.md.
"""

import re
from collections import defaultdict
from pathlib import Path

# Terminology definitions (from terminology.md)
TERMINOLOGY = {
    # Identity System
    "@Prime": {
        "correct": ["@Prime"],
        "incorrect": ["@Marker", "@God", "@Creator", "@Owner"],
        "context": "The creator and ultimate authority (INT0, God Mode)"
    },
    "@Worker": {
        "correct": ["@Worker", "@Worker-*"],
        "incorrect": ["@Agent", "@Bot", "@Assistant"],
        "context": "Execution agents with ZK-PoA verification"
    },

    # Economic System
    "EU": {
        "correct": ["EU", "Energy Unit"],
        "incorrect": ["energy", "power", "fuel"],
        "context": "Energy Unit, resource quota"
    },
    "Nectar": {
        "correct": ["Nectar"],
        "incorrect": ["reward", "points", "score"],
        "context": "Reward points for quality delivery"
    },
    "Utility": {
        "correct": ["Utility"],
        "incorrect": ["quality", "rating", "score"],
        "context": "Utility score (0-10)"
    },

    # Technical Architecture
    "ZK-PoA": {
        "correct": ["ZK-PoA", "Zero-Knowledge Proof of Authority"],
        "incorrect": ["ZKP", "PoA", "zero-knowledge"],
        "context": "Zero-Knowledge Proof of Authority"
    },
    "GCPP": {
        "correct": ["GCPP", "Global Coherent Propagation Protocol"],
        "incorrect": ["GCP", "propagation", "sync"],
        "context": "Global Coherent Propagation Protocol"
    },
    "ILS": {
        "correct": ["ILS", "In-situ Layer Shield"],
        "incorrect": ["shield", "protection", "guard"],
        "context": "In-situ Layer Shield (S1-S4)"
    },
    "3PC": {
        "correct": ["3PC", "Three-Party Consistency"],
        "incorrect": ["consistency", "sync", "backup"],
        "context": "Three-Party Consistency (SQLite+Git+Vector)"
    },

    # Governance
    "RFC": {
        "correct": ["RFC", "RFC-XXX"],
        "incorrect": ["proposal", "request", "ticket"],
        "context": "Request for Comments (proposal)"
    },
    "PDD": {
        "correct": ["PDD", "Proposal-Driven Development"],
        "incorrect": ["TDD", "BDD", "development"],
        "context": "Proposal-Driven Development"
    },

    # Life States
    "ALIVE": {
        "correct": ["ALIVE", "🟢 ALIVE"],
        "incorrect": ["running", "active", "online"],
        "context": "System is running"
    },
    "DORMANT": {
        "correct": ["DORMANT"],
        "incorrect": ["sleeping", "paused", "suspended"],
        "context": "System is dormant"
    },
    "TAMPERED": {
        "correct": ["TAMPERED"],
        "incorrect": ["corrupted", "broken", "damaged"],
        "context": "System has been tampered with"
    },

    # Layer System
    "L-2": {
        "correct": ["L-2", "Layer L-2"],
        "incorrect": ["L2", "Layer 2", "level 2"],
        "context": "Origin Layer"
    },
    "L-1": {
        "correct": ["L-1", "Layer L-1"],
        "incorrect": ["L1", "Layer 1", "level 1"],
        "context": "Philosophy Layer"
    },
    "L0": {
        "correct": ["L0", "Layer L0"],
        "incorrect": ["L-0", "Layer 0", "level 0"],
        "context": "Heaven Layer (Meta-Rules)"
    },
    "L1": {
        "correct": ["L1", "Layer L1"],
        "incorrect": ["L-1", "Layer 1", "level 1"],
        "context": "Vision Layer"
    },
    "L2": {
        "correct": ["L2", "Layer L2"],
        "incorrect": ["L-2", "Layer 2", "level 2"],
        "context": "Governance Layer"
    },
    "L3": {
        "correct": ["L3", "Layer L3"],
        "incorrect": ["L-3", "Layer 3", "level 3"],
        "context": "Execution Layer"
    },
    "L4": {
        "correct": ["L4", "Layer L4"],
        "incorrect": ["L-4", "Layer 4", "level 4"],
        "context": "Operational Layer"
    },
}

# Directories to check
CHECK_DIRS = [
    "00-origin",
    "01-philosophy",
    "02-heaven",
    "03-vision",
    "04-governance",
    "05-actors",
    "06-context",
    "07-memory",
    "08-infrastructure",
    "09-output",
    "10-support",
]

# Directories to exclude
EXCLUDE_DIRS = {
    ".git",
    ".conductor",
    ".omc",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "07-memory/09-audit",  # Nested git repo
}


class TerminologyChecker:
    """Check terminology consistency across markdown files."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.violations: dict[str, list[tuple[Path, int, str]]] = defaultdict(list)
        self.checked_files = 0
        self.total_violations = 0

    def should_check_file(self, file_path: Path) -> bool:
        """Determine if a file should be checked."""
        # Check if in excluded directory
        for exclude in EXCLUDE_DIRS:
            if exclude in str(file_path):
                return False

        # Only check markdown files
        return file_path.suffix == ".md"

    def check_file(self, file_path: Path):
        """Check a single file for terminology violations."""
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.split('\n')

            for line_num, line in enumerate(lines, 1):
                self.check_line(file_path, line_num, line)

            self.checked_files += 1

        except Exception as e:
            if self.verbose:
                print(f"⚠️  Error reading {file_path}: {e}")

    def check_line(self, file_path: Path, line_num: int, line: str):
        """Check a single line for terminology violations."""
        for term, rules in TERMINOLOGY.items():
            # Check for incorrect usage
            for incorrect in rules["incorrect"]:
                # Case-insensitive search for incorrect terms
                pattern = re.compile(r'\b' + re.escape(incorrect) + r'\b', re.IGNORECASE)
                if pattern.search(line):
                    # Check if it's not in a code block or link
                    if not self.is_in_code_or_link(line):
                        violation = f"Use '{rules['correct'][0]}' instead of '{incorrect}'"
                        self.violations[term].append((file_path, line_num, violation))
                        self.total_violations += 1

    def is_in_code_or_link(self, line: str) -> bool:
        """Check if the line is in a code block or link."""
        # Simple heuristic: check for code markers
        return '`' in line or '[' in line or '](' in line

    def check_directory(self, dir_path: Path):
        """Recursively check all markdown files in a directory."""
        if not dir_path.exists():
            if self.verbose:
                print(f"⚠️  Directory not found: {dir_path}")
            return

        for file_path in dir_path.rglob("*.md"):
            if self.should_check_file(file_path):
                self.check_file(file_path)

    def print_report(self):
        """Print the terminology check report."""
        print("\n" + "="*70)
        print("📚 Terminology Consistency Check Report")
        print("="*70)
        print(f"Files checked: {self.checked_files}")
        print(f"Total violations: {self.total_violations}")
        print("="*70)

        if self.total_violations == 0:
            print("\n✅ No terminology violations found!")
            return

        print("\n⚠️  Violations by Term:\n")

        for term, violations in sorted(self.violations.items()):
            if violations:
                print(f"\n📌 {term} ({len(violations)} violations)")
                print(f"   Context: {TERMINOLOGY[term]['context']}")
                print(f"   Correct: {', '.join(TERMINOLOGY[term]['correct'])}")
                print()

                # Group by file
                by_file = defaultdict(list)
                for file_path, line_num, violation in violations:
                    by_file[file_path].append((line_num, violation))

                for file_path, file_violations in sorted(by_file.items()):
                    print(f"   📄 {file_path}")
                    for line_num, violation in file_violations[:3]:  # Show first 3
                        print(f"      Line {line_num}: {violation}")
                    if len(file_violations) > 3:
                        print(f"      ... and {len(file_violations) - 3} more")

        print("\n" + "="*70)
        print("💡 Tip: Review and update terminology to maintain consistency")
        print("="*70)


def main():
    """Main execution function."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Check terminology consistency across SharedBrain"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--dir",
        type=str,
        help="Specific directory to check (default: all pillars)"
    )

    args = parser.parse_args()

    print("🚀 Starting Terminology Consistency Check\n")

    checker = TerminologyChecker(verbose=args.verbose)

    if args.dir:
        # Check specific directory
        dir_path = Path(args.dir)
        checker.check_directory(dir_path)
    else:
        # Check all pillar directories
        for dir_name in CHECK_DIRS:
            dir_path = Path(dir_name)
            if args.verbose:
                print(f"📁 Checking {dir_name}...")
            checker.check_directory(dir_path)

    checker.print_report()


if __name__ == "__main__":
    main()
