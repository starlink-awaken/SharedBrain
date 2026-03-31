#!/usr/bin/env python3
"""
Code Quality Dashboard

Generates a comprehensive quality report with metrics, trends, and recommendations.
"""

import json
import subprocess
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List
from datetime import datetime

@dataclass
class QualityMetrics:
    total_files: int
    total_lines: int
    avg_file_size: float
    architecture_violations: int
    security_issues: int
    test_coverage: float
    type_coverage: float
    doc_coverage: float
    grade: str

@dataclass
class Issue:
    category: str
    severity: str
    count: int
    files: List[str]

class QualityDashboard:
    def __init__(self, project_root: Path):
        self.root = project_root
        self.metrics = {}
        self.issues = []
    
    def analyze(self) -> QualityMetrics:
        """Run all analyses and generate metrics."""
        print("🔍 Analyzing codebase...")
        
        # File statistics
        py_files = list(self.root.rglob('*.py'))
        py_files = [f for f in py_files if '__pycache__' not in str(f)]
        
        total_lines = sum(len(f.read_text().splitlines()) for f in py_files)
        avg_size = total_lines / len(py_files) if py_files else 0
        
        # Architecture violations
        violations = self._count_architecture_violations()
        
        # Security issues
        security = self._count_security_issues()
        
        # Calculate grade
        grade = self._calculate_grade(
            violations, security, avg_size
        )
        
        return QualityMetrics(
            total_files=len(py_files),
            total_lines=total_lines,
            avg_file_size=avg_size,
            architecture_violations=violations,
            security_issues=security,
            test_coverage=0.0,  # Would need actual coverage data
            type_coverage=0.0,  # Would need mypy analysis
            doc_coverage=0.0,   # Would need docstring analysis
            grade=grade
        )
    
    def _count_architecture_violations(self) -> int:
        """Count architecture violations."""
        try:
            result = subprocess.run(
                ['python3', 'bin/validate_layer_isolation.py', '--json'],
                capture_output=True,
                text=True,
                cwd=self.root
            )
            data = json.loads(result.stdout)
            return data.get('total_violations', 0)
        except Exception:  # noqa: BLE001
            return -1
    
    def _count_security_issues(self) -> int:
        """Count security issues."""
        try:
            result = subprocess.run(
                ['grep', '-r', 'eval(', 'nucleus/', 'organs/', '--include=*.py'],
                capture_output=True,
                cwd=self.root
            )
            eval_count = len(result.stdout.decode().strip().split('\n'))
            
            result = subprocess.run(
                ['grep', '-r', 'exec(', 'nucleus/', 'organs/', '--include=*.py'],
                capture_output=True,
                cwd=self.root
            )
            exec_count = len(result.stdout.decode().strip().split('\n'))
            
            return eval_count + exec_count
        except Exception:  # noqa: BLE001
            return -1
    
    def _calculate_grade(self, violations: int, security: int, avg_size: float) -> str:
        """Calculate overall grade."""
        score = 100
        
        # Deduct for violations
        score -= violations * 2
        
        # Deduct for security issues
        score -= security * 5
        
        # Deduct for large files
        if avg_size > 300:
            score -= 10
        elif avg_size > 200:
            score -= 5
        
        # Convert to letter grade
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def generate_report(self, output_path: Path = None):
        """Generate HTML/JSON quality report."""
        metrics = self.analyze()
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'project': 'SharedBrain B-OS',
            'metrics': asdict(metrics),
            'recommendations': self._generate_recommendations(metrics)
        }
        
        # Save JSON
        if output_path:
            output_path.write_text(json.dumps(report, indent=2))
            print(f"📊 Report saved to {output_path}")
        
        # Print summary
        self._print_summary(metrics)
        
        return report
    
    def _generate_recommendations(self, metrics: QualityMetrics) -> List[Dict]:
        """Generate improvement recommendations."""
        recommendations = []
        
        if metrics.architecture_violations > 0:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'Architecture',
                'issue': f'{metrics.architecture_violations} layer violations',
                'action': 'Refactor to use BOS-URI or facades'
            })
        
        if metrics.security_issues > 0:
            recommendations.append({
                'priority': 'CRITICAL',
                'category': 'Security',
                'issue': f'{metrics.security_issues} security issues (eval/exec)',
                'action': 'Replace with safe alternatives immediately'
            })
        
        if metrics.avg_file_size > 250:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'Code Quality',
                'issue': f'Average file size {metrics.avg_file_size:.0f} lines',
                'action': 'Split large modules into smaller components'
            })
        
        if metrics.test_coverage < 80:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'Testing',
                'issue': f'Test coverage {metrics.test_coverage:.0f}%',
                'action': 'Add tests to reach 80% coverage'
            })
        
        return recommendations
    
    def _print_summary(self, metrics: QualityMetrics):
        """Print summary to console."""
        print("\n" + "="*60)
        print("📊 CODE QUALITY DASHBOARD")
        print("="*60)
        
        print(f"\n📁 Files: {metrics.total_files:,} ({metrics.total_lines:,} lines)")
        print(f"📏 Avg file size: {metrics.avg_file_size:.0f} lines")
        
        print(f"\n🏗️  Architecture violations: {metrics.architecture_violations}")
        print(f"🔐 Security issues: {metrics.security_issues}")
        
        grade_color = {
            'A': '🟢', 'B': '🟡', 'C': '🟠', 'D': '🔴', 'F': '🔴'
        }
        print(f"\n{grade_color.get(metrics.grade, '⚪')} Grade: {metrics.grade}")
        
        print("\n" + "="*60)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate quality dashboard')
    parser.add_argument('--output', '-o', help='Output JSON file')
    args = parser.parse_args()
    
    project_root = Path(__file__).parent.parent
    dashboard = QualityDashboard(project_root)
    
    output_path = Path(args.output) if args.output else None
    dashboard.generate_report(output_path)


if __name__ == '__main__':
    main()
EOF
chmod +x /Volumes/Work/Workspace/SharedBrain/tools/quality_dashboard.py && \
echo "✅ Quality dashboard created"
