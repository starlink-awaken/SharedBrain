#!/usr/bin/env python3
"""
Analyze Path References Script

Scans the codebase and generates a report of all hardcoded database paths
that should be updated to use ProjectPaths.
"""
import re
from pathlib import Path
import sys
from collections import defaultdict

# Add project root to path
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))


class PathReferenceAnalyzer:
    """Analyze hardcoded paths in the codebase."""
    
    # Patterns to search for
    DB_PATH_PATTERNS = [
        # Core databases
        r'nucleus/Z-Microkernel/data/\w+\.db',
        r'nucleus/Z_Microkernel/[^"\']+\.db',
        # Organ databases
        r'organs/D-\w+/data/[^"\']+\.db',
        # Crush database
        r'\.crush/crush\.db',
        # Logs
        r'\.crush/logs/\w+\.log',
        # Generic patterns
        r'organs/[^"\']+\.db',
        r'nucleus/[^"\']+\.db',
    ]
    
    def __init__(self):
        self.findings = defaultdict(list)
        self.stats = {
            "files_scanned": 0,
            "files_with_issues": 0,
            "total_references": 0,
        }
    
    def analyze_file(self, file_path: Path):
        """Analyze a single Python file."""
        self.stats["files_scanned"] += 1
        
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            file_findings = []
            
            for line_num, line in enumerate(lines, 1):
                for pattern in self.DB_PATH_PATTERNS:
                    matches = re.finditer(pattern, line)
                    for match in matches:
                        # Skip if it's in a comment
                        if line.strip().startswith('#'):
                            continue
                        
                        # Skip if it's already using ProjectPaths
                        if 'ProjectPaths' in line:
                            continue
                        
                        file_findings.append({
                            'line_num': line_num,
                            'line': line.strip(),
                            'path': match.group(0),
                        })
                        self.stats["total_references"] += 1
            
            if file_findings:
                self.findings[file_path] = file_findings
                self.stats["files_with_issues"] += 1
                
        except Exception as e:
            pass  # Skip files that can't be read
    
    def analyze_all_python_files(self):
        """Analyze all Python files in the project."""
        print("=" * 80)
        print("Path Reference Analysis")
        print("=" * 80)
        print("\nScanning Python files for hardcoded database paths...\n")
        
        # Find all Python files
        python_files = []
        for pattern in ['nucleus/**/*.py', 'organs/**/*.py', 'tests/**/*.py', 'bin/**/*.py']:
            python_files.extend(ROOT.glob(pattern))
        
        # Analyze each file
        for py_file in python_files:
            # Skip migration scripts
            if 'migration' in str(py_file) or 'paths.py' in str(py_file):
                continue
            
            self.analyze_file(py_file)
    
    def generate_report(self):
        """Generate analysis report."""
        print("=" * 80)
        print("Analysis Report")
        print("=" * 80)
        print(f"\nFiles scanned: {self.stats['files_scanned']}")
        print(f"Files with hardcoded paths: {self.stats['files_with_issues']}")
        print(f"Total hardcoded path references: {self.stats['total_references']}")
        print("\n" + "=" * 80)
        print("Files Requiring Updates")
        print("=" * 80)
        
        if not self.findings:
            print("\n✅ No hardcoded paths found!")
            return
        
        # Group by directory
        by_directory = defaultdict(list)
        for file_path, findings in self.findings.items():
            dir_name = file_path.parent.relative_to(ROOT)
            by_directory[dir_name].append((file_path, findings))
        
        # Print grouped results
        for dir_name in sorted(by_directory.keys(), key=str):
            print(f"\n📁 {dir_name}/")
            for file_path, findings in by_directory[dir_name]:
                print(f"\n  📄 {file_path.name}")
                for finding in findings[:3]:  # Show first 3 findings per file
                    print(f"     Line {finding['line_num']}: {finding['path']}")
                if len(findings) > 3:
                    print(f"     ... and {len(findings) - 3} more")
        
        print("\n" + "=" * 80)
        print("Recommended Actions")
        print("=" * 80)
        print("""
1. Update database initialization code to use ProjectPaths:
   
   OLD: db_path = "organs/D-Economy/data/ACT-metabolic.db"
   NEW: db_path = str(ProjectPaths.get_db_path("economy", "metabolic.db"))
   
2. Add import at the top of each file:
   
   from nucleus.Z_Microkernel.organs.paths import ProjectPaths
   
3. Common replacements:
   
   Core databases:
   - "nucleus/Z-Microkernel/data/sessions.db" 
     → str(ProjectPaths.get_core_db_path("sessions.db"))
   
   Organ databases:
   - "organs/D-Economy/data/ACT-metabolic.db"
     → str(ProjectPaths.get_db_path("economy", "metabolic.db"))
   
   Logs:
   - ".crush/logs/crush.log"
     → str(ProjectPaths.get_log_path("app", "crush.log"))

4. Test after each update:
   pytest tests/ -v
        """)
        
        # Generate detailed report file
        report_path = ROOT / "docs" / "90-internal" / "PATH_REFERENCES_TO_UPDATE.md"
        self._generate_detailed_report(report_path)
        print(f"\n📝 Detailed report saved to: {report_path.relative_to(ROOT)}")
    
    def _generate_detailed_report(self, report_path: Path):
        """Generate detailed markdown report."""
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("""---
Type: Internal
Status: ACTIVE
Layer: L4
Summary: Path references that need to be updated to use ProjectPaths module
Created: '2026-03-07'
Updated: '2026-03-07'
Tags:
  - migration
  - path-references
  - phase-3
---

# Path References To Update

This document lists all hardcoded database and log paths that should be updated
to use the `ProjectPaths` module.

## Summary

""")
            f.write(f"- **Files with hardcoded paths**: {self.stats['files_with_issues']}\n")
            f.write(f"- **Total path references**: {self.stats['total_references']}\n\n")
            
            f.write("## Files Requiring Updates\n\n")
            
            for file_path in sorted(self.findings.keys(), key=lambda p: str(p.relative_to(ROOT))):
                findings = self.findings[file_path]
                f.write(f"### `{file_path.relative_to(ROOT)}`\n\n")
                f.write(f"**References found**: {len(findings)}\n\n")
                
                for finding in findings:
                    f.write(f"- Line {finding['line_num']}: `{finding['path']}`\n")
                    f.write(f"  ```python\n")
                    f.write(f"  {finding['line']}\n")
                    f.write(f"  ```\n\n")
            
            f.write("""
## Update Guide

### 1. Add Import

Add this import at the top of each file:

```python
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
```

### 2. Replace Path References

#### Core Databases

```python
# OLD
db_path = "nucleus/Z-Microkernel/data/sessions.db"

# NEW
db_path = str(ProjectPaths.get_core_db_path("sessions.db"))
```

#### Organ Databases

```python
# OLD
db_path = "organs/D-Economy/data/ACT-metabolic.db"

# NEW
db_path = str(ProjectPaths.get_db_path("economy", "metabolic.db"))
```

#### Log Files

```python
# OLD
log_path = ".crush/logs/crush.log"

# NEW
log_path = str(ProjectPaths.get_log_path("app", "crush.log"))
```

### 3. Test After Updates

```bash
# Run tests to verify
pytest tests/ -v

# Check for any remaining hardcoded paths
python3 bin/devtools/migration/analyze_path_references.py
```

---

**Generated**: 2026-03-07  
**Status**: Phase 3 - Code Reference Updates
""")


def main():
    """Main analysis function."""
    analyzer = PathReferenceAnalyzer()
    analyzer.analyze_all_python_files()
    analyzer.generate_report()


if __name__ == "__main__":
    main()
