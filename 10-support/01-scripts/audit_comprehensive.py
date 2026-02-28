#!/usr/bin/env python3
"""
SharedBrain 全面治理和审计系统
Comprehensive Governance and Audit System

执行全方位的系统审计，包括：
- 架构完整性检查
- 治理规则验证
- 代码质量审计
- 安全合规检查
- 文档完整性验证
- 系统健康状态
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# 添加系统路径
ROOT_DIR = Path(__file__).parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/governance"))


class ComprehensiveAuditor:
    """全面审计器"""

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "audits": {}
        }
        self.issues = []
        self.warnings = []
        self.successes = []

    def run_all_audits(self):
        """运行所有审计"""
        print("=" * 80)
        print("🔍 SharedBrain 全面治理和审计")
        print("=" * 80)
        print()

        # 1. 架构完整性审计
        self.audit_architecture()

        # 2. 治理系统审计
        self.audit_governance()

        # 3. AGE 系统审计
        self.audit_age_system()

        # 4. 文档完整性审计
        self.audit_documentation()

        # 5. 代码质量审计
        self.audit_code_quality()

        # 6. 安全合规审计
        self.audit_security()

        # 7. 系统健康审计
        self.audit_system_health()

        # 生成报告
        self.generate_report()

    def audit_architecture(self):
        """审计架构完整性"""
        print("📐 [1/7] 架构完整性审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "checks": []
        }

        # 检查 10 大支柱
        pillars = [
            ("00-origin", "L-2", "Genesis Origin Layer"),
            ("01-philosophy", "L-1", "Philosophy Layer"),
            ("02-heaven", "L0", "Heaven Layer"),
            ("03-vision", "L1", "Vision Layer"),
            ("04-governance", "L2", "Governance Layer"),
            ("05-actors", "L3", "Actors Layer"),
            ("06-context", "L3", "Context Layer"),
            ("07-memory", "L4", "Memory Layer"),
            ("08-infrastructure", "L4", "Infrastructure Layer"),
            ("09-output", "L4", "Output Layer"),
            ("10-support", "L4", "Support Layer"),
        ]

        for pillar_dir, layer, name in pillars:
            pillar_path = self.root_dir / pillar_dir
            exists = pillar_path.exists()

            check = {
                "name": f"{name} ({layer})",
                "path": str(pillar_path),
                "exists": exists,
                "status": "✅" if exists else "❌"
            }

            if exists:
                # 检查 INDEX.md
                index_path = pillar_path / "INDEX.md"
                check["has_index"] = index_path.exists()
                if not index_path.exists():
                    self.warnings.append(f"缺少 INDEX.md: {pillar_dir}")
            else:
                self.issues.append(f"支柱目录不存在: {pillar_dir}")
                audit_result["status"] = "FAIL"

            audit_result["checks"].append(check)
            print(f"  {check['status']} {check['name']}: {pillar_path.name}")

        self.results["audits"]["architecture"] = audit_result
        print()

    def audit_governance(self):
        """审计治理系统"""
        print("⚖️  [2/7] 治理系统审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "components": []
        }

        # 检查治理组件
        governance_dir = self.root_dir / "08-infrastructure/02-systems/governance"

        critical_components = [
            "l0_auditor_v2.py",
            "in_situ_governor.py",
            "health_manager.py",
            "ils_gateway.py",
            "evo_engine.py"
        ]

        for component in critical_components:
            component_path = governance_dir / component
            exists = component_path.exists()

            check = {
                "name": component,
                "path": str(component_path),
                "exists": exists,
                "status": "✅" if exists else "❌"
            }

            if exists:
                # 检查文件大小（确保不是空文件）
                size = component_path.stat().st_size
                check["size"] = size
                check["valid"] = size > 100

                if size < 100:
                    self.warnings.append(f"治理组件文件过小: {component}")
            else:
                self.issues.append(f"关键治理组件缺失: {component}")
                audit_result["status"] = "FAIL"

            audit_result["components"].append(check)
            print(f"  {check['status']} {component}")

        # 检查 L0 审计数据库
        audit_db = governance_dir / "l0_audit.db"
        if audit_db.exists():
            try:
                conn = sqlite3.connect(str(audit_db))
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM audit_logs")
                count = cursor.fetchone()[0]
                conn.close()

                audit_result["audit_logs_count"] = count
                print(f"  ✅ L0 审计日志: {count} 条记录")
                self.successes.append(f"L0 审计系统运行正常，{count} 条记录")
            except Exception as e:
                self.warnings.append(f"L0 审计数据库读取失败: {e}")
                print("  ⚠️  L0 审计数据库读取失败")
        else:
            self.warnings.append("L0 审计数据库不存在")
            print("  ⚠️  L0 审计数据库不存在")

        self.results["audits"]["governance"] = audit_result
        print()

    def audit_age_system(self):
        """审计 AGE 系统"""
        print("🤖 [3/7] AGE 自治治理引擎审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "components": [],
            "capabilities": []
        }

        age_dir = self.root_dir / "08-infrastructure/02-systems/age"

        # 检查核心组件
        core_components = [
            "age_engine.py",
            "policy_engine.py",
            "capability_manager.py",
            "execution_engine.py",
            "scheduler.py",
            "feedback_analyzer.py",
            "adaptive_learning.py",
            "mapek.py"
        ]

        for component in core_components:
            component_path = age_dir / component
            exists = component_path.exists()

            check = {
                "name": component,
                "exists": exists,
                "status": "✅" if exists else "❌"
            }

            if not exists:
                self.issues.append(f"AGE 核心组件缺失: {component}")
                audit_result["status"] = "FAIL"

            audit_result["components"].append(check)
            print(f"  {check['status']} {component}")

        # 检查能力
        capabilities_dir = age_dir / "capabilities"
        if capabilities_dir.exists():
            capabilities = list(capabilities_dir.glob("*_capability.py"))
            audit_result["capabilities_count"] = len(capabilities)

            for cap in capabilities:
                audit_result["capabilities"].append(cap.name)
                print(f"  ✅ 能力: {cap.name}")

            self.successes.append(f"AGE 系统有 {len(capabilities)} 个能力")
        else:
            self.warnings.append("AGE 能力目录不存在")

        # 检查策略配置
        policy_file = self.root_dir / "04-governance/04-policies/age-policies.yaml"
        if policy_file.exists():
            print("  ✅ 策略配置文件存在")
            self.successes.append("AGE 策略配置完整")
        else:
            self.issues.append("AGE 策略配置文件缺失")
            audit_result["status"] = "FAIL"
            print("  ❌ 策略配置文件缺失")

        # 检查测试
        tests_dir = age_dir / "tests"
        if tests_dir.exists():
            test_files = list(tests_dir.glob("test_*.py"))
            audit_result["test_count"] = len(test_files)
            print(f"  ✅ 测试文件: {len(test_files)} 个")

            if len(test_files) < 10:
                self.warnings.append(f"AGE 测试覆盖可能不足: 仅 {len(test_files)} 个测试文件")
        else:
            self.warnings.append("AGE 测试目录不存在")

        self.results["audits"]["age"] = audit_result
        print()

    def audit_documentation(self):
        """审计文档完整性"""
        print("📚 [4/7] 文档完整性审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "documents": []
        }

        # 关键文档
        critical_docs = [
            "README.md",
            "AGENTS.md",
            "00-origin/INDEX.md",
            "02-heaven/INDEX.md",
            "04-governance/INDEX.md",
            "08-infrastructure/INDEX.md",
        ]

        for doc_path in critical_docs:
            full_path = self.root_dir / doc_path
            exists = full_path.exists()

            check = {
                "path": doc_path,
                "exists": exists,
                "status": "✅" if exists else "❌"
            }

            if exists:
                size = full_path.stat().st_size
                check["size"] = size

                if size < 100:
                    self.warnings.append(f"文档内容过少: {doc_path}")
            else:
                self.issues.append(f"关键文档缺失: {doc_path}")
                audit_result["status"] = "FAIL"

            audit_result["documents"].append(check)
            print(f"  {check['status']} {doc_path}")

        # 检查 RFC 文档
        rfc_dir = self.root_dir / "04-governance/01-rfc"
        if rfc_dir.exists():
            rfcs = list(rfc_dir.rglob("RFC-*.md"))
            audit_result["rfc_count"] = len(rfcs)
            print(f"  ✅ RFC 文档: {len(rfcs)} 个")
            self.successes.append(f"系统有 {len(rfcs)} 个 RFC 文档")

        self.results["audits"]["documentation"] = audit_result
        print()

    def audit_code_quality(self):
        """审计代码质量"""
        print("💎 [5/7] 代码质量审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "metrics": {}
        }

        # 统计 Python 文件
        py_files = list(self.root_dir.rglob("*.py"))
        py_files = [f for f in py_files if ".venv" not in str(f) and "node_modules" not in str(f)]

        audit_result["metrics"]["total_py_files"] = len(py_files)
        print(f"  📊 Python 文件总数: {len(py_files)}")

        # 统计测试文件
        test_files = [f for f in py_files if "test_" in f.name or f.name.startswith("test")]
        audit_result["metrics"]["test_files"] = len(test_files)
        print(f"  🧪 测试文件数: {len(test_files)}")

        # 计算测试覆盖率（粗略估算）
        if len(py_files) > 0:
            test_ratio = len(test_files) / len(py_files) * 100
            audit_result["metrics"]["test_ratio"] = round(test_ratio, 2)
            print(f"  📈 测试文件比例: {test_ratio:.1f}%")

            if test_ratio < 20:
                self.warnings.append(f"测试覆盖率可能不足: {test_ratio:.1f}%")

        # 检查大文件（可能需要重构）
        large_files = []
        for py_file in py_files:
            try:
                lines = len(py_file.read_text().splitlines())
                if lines > 500:
                    large_files.append((py_file.name, lines))
            except Exception:
                pass

        if large_files:
            audit_result["metrics"]["large_files"] = len(large_files)
            print(f"  ⚠️  大文件 (>500行): {len(large_files)} 个")
            for name, lines in sorted(large_files, key=lambda x: x[1], reverse=True)[:5]:
                print(f"      - {name}: {lines} 行")
                self.warnings.append(f"大文件可能需要重构: {name} ({lines} 行)")

        self.results["audits"]["code_quality"] = audit_result
        print()

    def audit_security(self):
        """审计安全合规"""
        print("🔒 [6/7] 安全合规审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "checks": []
        }

        # 检查敏感信息泄露
        print("  🔍 检查敏感信息...")

        sensitive_patterns = [
            ("password", "密码"),
            ("api_key", "API密钥"),
            ("secret", "密钥"),
            ("token", "令牌"),
        ]

        py_files = list(self.root_dir.rglob("*.py"))
        py_files = [f for f in py_files if ".venv" not in str(f)]

        for pattern, desc in sensitive_patterns:
            found_files = []
            for py_file in py_files[:100]:  # 限制检查数量
                try:
                    content = py_file.read_text().lower()
                    if pattern in content and "=" in content:
                        # 简单检查是否有硬编码
                        lines = content.splitlines()
                        for line in lines:
                            if pattern in line and "=" in line and not line.strip().startswith("#"):
                                found_files.append(py_file.name)
                                break
                except Exception:
                    pass

            check = {
                "description": desc,
                "found_count": len(found_files),
                "status": "⚠️" if found_files else "✅"
            }

            if found_files:
                self.warnings.append(f"可能存在硬编码{desc}: {len(found_files)} 个文件")
                print(f"  ⚠️  可能存在硬编码{desc}: {len(found_files)} 个文件")
            else:
                print(f"  ✅ 未发现硬编码{desc}")

            audit_result["checks"].append(check)

        # 检查安全组件
        security_dir = self.root_dir / "08-infrastructure/02-systems/security"
        if security_dir.exists():
            print("  ✅ 安全系统目录存在")
            self.successes.append("安全系统已部署")
        else:
            self.warnings.append("安全系统目录不存在")
            print("  ⚠️  安全系统目录不存在")

        self.results["audits"]["security"] = audit_result
        print()

    def audit_system_health(self):
        """审计系统健康状态"""
        print("💚 [7/7] 系统健康状态审计")
        print("-" * 80)

        audit_result = {
            "status": "PASS",
            "health_checks": []
        }

        # 检查关键系统目录
        critical_systems = [
            "08-infrastructure/02-systems/age",
            "08-infrastructure/02-systems/governance",
            "08-infrastructure/02-systems/hive",
            "08-infrastructure/02-systems/core",
        ]

        for system_path in critical_systems:
            full_path = self.root_dir / system_path
            exists = full_path.exists()

            check = {
                "system": system_path.split("/")[-1],
                "path": system_path,
                "exists": exists,
                "status": "✅" if exists else "❌"
            }

            if exists:
                # 统计文件数
                py_files = list(full_path.rglob("*.py"))
                check["file_count"] = len(py_files)
                print(f"  ✅ {check['system']}: {len(py_files)} 个文件")
            else:
                self.issues.append(f"关键系统目录缺失: {system_path}")
                audit_result["status"] = "FAIL"
                print(f"  ❌ {check['system']}: 目录不存在")

            audit_result["health_checks"].append(check)

        # 检查内存和状态目录
        memory_dir = self.root_dir / "07-memory"
        if memory_dir.exists():
            state_dir = memory_dir / "05-state"
            if state_dir.exists():
                db_files = list(state_dir.glob("*.db"))
                print(f"  ✅ 状态数据库: {len(db_files)} 个")
                audit_result["state_databases"] = len(db_files)
            else:
                self.warnings.append("状态目录不存在")

        self.results["audits"]["system_health"] = audit_result
        print()

    def generate_report(self):
        """生成审计报告"""
        print("=" * 80)
        print("📊 审计报告汇总")
        print("=" * 80)
        print()

        # 统计
        total_issues = len(self.issues)
        total_warnings = len(self.warnings)
        total_successes = len(self.successes)

        # 计算总体状态
        if total_issues == 0:
            overall_status = "✅ PASS"
        elif total_issues < 5:
            overall_status = "⚠️  PASS WITH WARNINGS"
        else:
            overall_status = "❌ FAIL"

        print(f"总体状态: {overall_status}")
        print(f"审计时间: {self.results['timestamp']}")
        print()
        print(f"✅ 成功项: {total_successes}")
        print(f"⚠️  警告项: {total_warnings}")
        print(f"❌ 问题项: {total_issues}")
        print()

        # 显示问题
        if self.issues:
            print("🔴 关键问题:")
            for i, issue in enumerate(self.issues, 1):
                print(f"  {i}. {issue}")
            print()

        # 显示警告
        if self.warnings:
            print("🟡 警告信息:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
            print()

        # 显示成功项（前5个）
        if self.successes:
            print("🟢 主要成功项:")
            for i, success in enumerate(self.successes[:5], 1):
                print(f"  {i}. {success}")
            print()

        # 保存详细报告
        report_path = self.root_dir / "AUDIT_REPORT.json"
        self.results["summary"] = {
            "overall_status": overall_status,
            "total_issues": total_issues,
            "total_warnings": total_warnings,
            "total_successes": total_successes
        }
        self.results["issues"] = self.issues
        self.results["warnings"] = self.warnings
        self.results["successes"] = self.successes

        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)

        print(f"📄 详细报告已保存: {report_path}")
        print()

        # 建议
        print("💡 建议:")
        if total_issues > 0:
            print("  1. 优先修复关键问题")
        if total_warnings > 5:
            print("  2. 逐步解决警告项")
        if total_issues == 0 and total_warnings == 0:
            print("  1. 系统状态良好，继续保持")
            print("  2. 可以考虑进行性能优化")
        print()

        print("=" * 80)
        print("审计完成！")
        print("=" * 80)


def main():
    """主函数"""
    root_dir = Path(__file__).parent
    auditor = ComprehensiveAuditor(root_dir)
    auditor.run_all_audits()


if __name__ == "__main__":
    main()
