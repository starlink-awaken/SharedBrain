#!/usr/bin/env python3

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
Auto-generated script to fix all Authority issues in SharedBrain

Run this script to apply all fixes:
    python fix_all_authority_issues.py
"""

import re
from pathlib import Path

# Configuration
ROOT_DIR = Path.cwd()

# File authority mappings
MISSING_AUTHORITY_FIXES = {
    # docs/sessions/
    "docs/sessions/FINAL_SESSION_SUMMARY.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    "docs/sessions/FINAL_SUMMARY.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    "docs/sessions/IMPLEMENTATION_PROGRESS.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    "docs/sessions/P1.1_ast_path_scanner_summary.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    "docs/sessions/P1.5_cognitive_bus_api_improvement_summary.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    "docs/sessions/hardcoded_paths_report.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md",
    # docs/90-internal/
    "docs/90-internal/CLEANUP_LOG.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/DIGESTION_LEDGER.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/MIGRATION_GUIDE.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/RESTRUCTURE_SUMMARY.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/TEAM_NOTIFICATION.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/VERIFICATION_REPORT.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/WORKSPACE_COGNITIVE_MAP.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/testing/TESTING_STANDARDS.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/90-internal/testing/TESTING_WORKFLOW.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    # docs/99-analysis/
    "docs/99-analysis/README.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/architecture-overview.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/bos-uri-routing.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-economy.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-execution.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-excretion.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-genesis.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-immunity.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-d-memory.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-z-core.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-z-microkernel.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/component-z-spore.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/deep-undersanding.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/design-philosophy.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/further-exploration.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/navigation-files.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/quick-reference.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/startup-flow.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "docs/99-analysis/symphony-protocol.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    # conductor/
    "conductor/index.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/tracks.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/product.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/workflow.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/tech-stack.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/product-guidelines.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    "conductor/code_styleguides/python.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md",
    # Special files
    "nucleus/Z-Core/L1-Intent/COMPUTE_FRAMEWORK.md": "SELF",
    "nucleus/Z-Core/L1-Intent/HIVE_WISDOM.md": "SELF",
    # organs/D-Genesis/rules/
    "organs/D-Genesis/organs/R3-ACT-GEN-meta-rules-v6-draft.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/organs/R3-ACT-GEN-new_agents.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-03-system-entropy-standard.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-b-os-physiological-systems-mapping.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-creation-protocol.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-semantic-filesystem.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-system-hygiene-standard.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-system-interface-standard.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    "organs/D-Genesis/rules/R2-HER-GEN-system-layering.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    # organs/D-Excretion/rules/
    "organs/D-Excretion/rules/R2-HER-EXC-08-digital-oblivion-axiom.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-08_membrane_protocol.md",
    "organs/D-Excretion/rules/R2-HER-EXC-retention-trash.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-08_membrane_protocol.md",
    # organs/D-Immunity/
    "organs/D-Immunity/SECURITY.md": "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-04_membrane_specification.md",
    # tests/
    "tests/INDEX.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    # Root level
    "AGENTS.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md",
    "CONTRIBUTING.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md",
    "CODE_OF_CONDUCT.md": "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md",
}

BROKEN_REFERENCE_FIXES = [
    # (file_path, old_authority, new_authority)
    (
        "nucleus/Z-Core/L2-Law/README.md",
        "nucleus/Z-Core/L0-Genome/",
        "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md",
    ),
    (
        "nucleus/Z-Core/L1-Intent/README.md",
        "nucleus/Z-Core/L0-Genome/",
        "nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md",
    ),
    (
        "nucleus/Z-Core/L2-Law/rules/R2-ACT-SYS-AX01-00_Truth_Seeking_Protocol.md",
        "SOUL.md Axiom (S2), (S6)",
        "SOUL.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-creation-protocol.md",
        "02-Law/01-constitution/charter.md",
        "nucleus/Z-Core/L2-Law/rules/R2-ACT-SYS-CT01-law_08_charter.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-semantic-filesystem.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-system-interface-standard.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-system-hygiene-standard.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-system-layering.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-b-os-physiological-systems-mapping.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "organs/D-Genesis/rules/R2-HER-GEN-03-system-entropy-standard.md",
        "00-soul/02-morphogenesis/03-agent-ontology.md",
        "nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ON01-02_agent_ontology.md",
    ),
    (
        "nucleus/Z-Core/L1-Intent/COMPUTE_FRAMEWORK.md",
        "Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-19_cognitive_arbitrage_axiom.md",
        "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md",
    ),
    ("AGENTS.md", "path/to/rule.md", "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md"),
]


def add_authority_field(file_path: str, authority: str) -> bool:
    """Add Authority field to a file missing it."""
    try:
        full_path = ROOT_DIR / file_path
        if not full_path.exists():
            print(f"⚠️  File not found: {file_path}")
            return False

        content = full_path.read_text(encoding="utf-8")

        # Check if frontmatter exists
        if not content.startswith("---"):
            # Add frontmatter with Authority
            new_content = f"""---
Type: Markdown
Status: Active
Authority: {authority}
---

{content}"""
        else:
            # Add Authority after frontmatter opening
            lines = content.split("\n")
            insert_pos = 1

            # Find first key-value pair
            for i, line in enumerate(lines[1:], 1):
                if ":" in line and not line.startswith("#"):
                    insert_pos = i
                    break

            # Insert Authority field
            lines.insert(insert_pos, f"Authority: {authority}")
            new_content = "\n".join(lines)

        full_path.write_text(new_content, encoding="utf-8")
        print(f"✓ Added Authority to {file_path}")
        return True
    except Exception as e:
        print(f"✗ Failed to add Authority to {file_path}: {e}")
        return False


def fix_broken_reference(file_path: str, old_authority: str, new_authority: str) -> bool:
    """Fix a broken Authority reference."""
    try:
        full_path = ROOT_DIR / file_path
        if not full_path.exists():
            print(f"⚠️  File not found: {file_path}")
            return False

        content = full_path.read_text(encoding="utf-8")

        # Replace broken reference
        # Handle multi-line Authority blocks
        if "Authority:" in content:
            # Simple replacement
            pattern = r'(Authority:\s*)([^\n\'"]*)'

            def replace_func(match):
                current = match.group(2).strip()
                if old_authority in current:
                    return match.group(1) + new_authority
                return match.group(0)

            new_content = re.sub(pattern, replace_func, content, flags=re.MULTILINE)

            if new_content != content:
                full_path.write_text(new_content, encoding="utf-8")
                print(f"✓ Fixed reference in {file_path}")
                return True
            else:
                print(f"⚠️  Pattern not found in {file_path}")
                return False

        return False
    except Exception as e:
        print(f"✗ Failed to fix reference in {file_path}: {e}")
        return False


def main():
    """Main function to apply all fixes."""
    print("=" * 80)
    print("AUTHORITY ISSUES FIX SCRIPT")
    print("=" * 80)

    fixed_count = 0

    # Fix missing Authority
    print(f"\n📝 Fixing missing Authority ({len(MISSING_AUTHORITY_FIXES)} files)...")
    for file_path, authority in MISSING_AUTHORITY_FIXES.items():
        if add_authority_field(file_path, authority):
            fixed_count += 1

    # Fix broken references
    print(f"\n🔗 Fixing broken references ({len(BROKEN_REFERENCE_FIXES)} files)...")
    for file_path, old_auth, new_auth in BROKEN_REFERENCE_FIXES:
        if fix_broken_reference(file_path, old_auth, new_auth):
            fixed_count += 1

    print(f"\n{'=' * 80}")
    print(f"✓ Total fixes applied: {fixed_count}")
    print(f"{'=' * 80}")
    print("\nNext steps:")
    print("1. Run authority audit to verify: python bin/devtools/authority_audit.py")
    print("2. Review results to ensure all issues are resolved")
    print("=" * 80)


if __name__ == "__main__":
    main()
