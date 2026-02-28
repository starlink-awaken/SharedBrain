#!/usr/bin/env python3
"""
文档治理脚本
Document Governance Script

对项目根目录和一级子目录的文档进行全面治理：
1. 识别和分类文档
2. 检查文档规范性
3. 整理和归档文档
4. 生成治理报告
"""

import json
from datetime import datetime
from pathlib import Path


class DocumentGovernor:
    """文档治理器"""

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.report = {
            "timestamp": datetime.now().isoformat(),
            "root_docs": [],
            "subdirs": {},
            "issues": [],
            "recommendations": []
        }

        # 文档分类
        self.doc_categories = {
            "core": ["README.md", "SOUL.md", "AGENTS.md", "CHANGELOG.md"],
            "governance": ["GOVERNANCE_AUDIT_SUMMARY.md", "SECURITY.md", "CODE_OF_CONDUCT.md"],
            "contribution": ["CONTRIBUTING.md", "LICENSE"],
            "configuration": ["CONFIGURATION.md", ".env.example"],
            "operations": ["runbook.md", "Makefile"],
            "planning": ["task_plan.md", "findings.md", "progress.md"],
            "age_summaries": [],  # 动态识别
            "work_summaries": [],  # 动态识别
            "todo": [],  # 动态识别
            "temp": []  # 临时文件
        }

    def run_governance(self):
        """运行文档治理"""
        print("=" * 80)
        print("📚 文档治理开始")
        print("=" * 80)
        print()

        # 1. 扫描根目录文档
        self.scan_root_docs()

        # 2. 扫描一级子目录
        self.scan_subdirectories()

        # 3. 检查文档规范
        self.check_doc_standards()

        # 4. 生成建议
        self.generate_recommendations()

        # 5. 生成报告
        self.generate_report()

    def scan_root_docs(self):
        """扫描根目录文档"""
        print("📄 扫描根目录文档...")
        print("-" * 80)

        md_files = list(self.root_dir.glob("*.md"))

        for md_file in sorted(md_files):
            doc_info = self.analyze_document(md_file)
            self.report["root_docs"].append(doc_info)

            # 分类
            if "AGE" in md_file.name and "SUMMARY" in md_file.name:
                self.doc_categories["age_summaries"].append(md_file.name)
            elif "WORK" in md_file.name and ("SUMMARY" in md_file.name or "COMPLETE" in md_file.name):
                self.doc_categories["work_summaries"].append(md_file.name)
            elif "TODO" in md_file.name:
                self.doc_categories["todo"].append(md_file.name)

            print(f"  ✓ {md_file.name} ({doc_info['size']} bytes, {doc_info['lines']} 行)")

        print(f"\n  总计: {len(md_files)} 个 Markdown 文件")
        print()

    def scan_subdirectories(self):
        """扫描一级子目录"""
        print("📁 扫描一级子目录...")
        print("-" * 80)

        # 关注的一级目录
        important_dirs = [
            "00-origin", "01-philosophy", "02-heaven",
            "03-vision", "04-governance", "05-actors",
            "06-context", "07-memory", "08-infrastructure",
            "09-output", "10-support", "docs"
        ]

        for dir_name in important_dirs:
            dir_path = self.root_dir / dir_name
            if not dir_path.exists():
                self.report["issues"].append(f"目录不存在: {dir_name}")
                print(f"  ⚠️  {dir_name}: 不存在")
                continue

            dir_info = self.analyze_directory(dir_path)
            self.report["subdirs"][dir_name] = dir_info

            status = "✓" if dir_info["has_index"] else "⚠️"
            print(f"  {status} {dir_name}: {dir_info['file_count']} 文件, INDEX: {dir_info['has_index']}")

        print()

    def analyze_document(self, file_path: Path) -> dict:
        """分析单个文档"""
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.splitlines()

            # 检查 frontmatter
            has_frontmatter = content.startswith('---')

            # 提取元数据
            metadata = {}
            if has_frontmatter:
                frontmatter_end = content.find('---', 3)
                if frontmatter_end > 0:
                    frontmatter = content[3:frontmatter_end]
                    for line in frontmatter.splitlines():
                        if ':' in line:
                            key, value = line.split(':', 1)
                            metadata[key.strip()] = value.strip()

            return {
                "name": file_path.name,
                "size": file_path.stat().st_size,
                "lines": len(lines),
                "has_frontmatter": has_frontmatter,
                "metadata": metadata,
                "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
            }
        except Exception as e:
            return {
                "name": file_path.name,
                "error": str(e)
            }

    def analyze_directory(self, dir_path: Path) -> dict:
        """分析目录"""
        files = list(dir_path.glob("*"))
        md_files = list(dir_path.glob("*.md"))

        has_index = (dir_path / "INDEX.md").exists()
        has_readme = (dir_path / "README.md").exists()

        return {
            "path": str(dir_path),
            "file_count": len(files),
            "md_count": len(md_files),
            "has_index": has_index,
            "has_readme": has_readme,
            "files": [f.name for f in files if f.is_file()][:10]  # 前10个文件
        }

    def check_doc_standards(self):
        """检查文档规范"""
        print("🔍 检查文档规范...")
        print("-" * 80)

        issues_found = 0

        # 检查核心文档是否存在
        for doc in self.doc_categories["core"]:
            doc_path = self.root_dir / doc
            if not doc_path.exists():
                self.report["issues"].append(f"核心文档缺失: {doc}")
                print(f"  ❌ 核心文档缺失: {doc}")
                issues_found += 1
            else:
                print(f"  ✓ 核心文档存在: {doc}")

        # 检查 AGE 总结文档数量
        age_summaries = self.doc_categories["age_summaries"]
        if len(age_summaries) > 5:
            self.report["issues"].append(f"AGE 总结文档过多: {len(age_summaries)} 个")
            print(f"  ⚠️  AGE 总结文档过多: {len(age_summaries)} 个（建议归档）")
            issues_found += 1

        # 检查工作总结文档
        work_summaries = self.doc_categories["work_summaries"]
        if len(work_summaries) > 3:
            self.report["issues"].append(f"工作总结文档过多: {len(work_summaries)} 个")
            print(f"  ⚠️  工作总结文档过多: {len(work_summaries)} 个（建议归档）")
            issues_found += 1

        # 检查 TODO 文档
        todo_docs = self.doc_categories["todo"]
        if len(todo_docs) > 2:
            self.report["issues"].append(f"TODO 文档过多: {len(todo_docs)} 个")
            print(f"  ⚠️  TODO 文档过多: {len(todo_docs)} 个（建议合并）")
            issues_found += 1

        print(f"\n  发现 {issues_found} 个问题")
        print()

    def generate_recommendations(self):
        """生成治理建议"""
        print("💡 生成治理建议...")
        print("-" * 80)

        recommendations = []

        # 1. AGE 文档归档建议
        age_summaries = self.doc_categories["age_summaries"]
        if len(age_summaries) > 5:
            recommendations.append({
                "priority": "HIGH",
                "category": "归档",
                "action": f"将 {len(age_summaries)} 个 AGE 总结文档归档到 09-output/age-summaries/",
                "files": age_summaries
            })
            print(f"  📦 HIGH: 归档 {len(age_summaries)} 个 AGE 总结文档")

        # 2. 工作总结归档建议
        work_summaries = self.doc_categories["work_summaries"]
        if len(work_summaries) > 3:
            recommendations.append({
                "priority": "MEDIUM",
                "category": "归档",
                "action": f"将 {len(work_summaries)} 个工作总结文档归档到 09-output/work-sessions/",
                "files": work_summaries
            })
            print(f"  📦 MEDIUM: 归档 {len(work_summaries)} 个工作总结文档")

        # 3. TODO 文档合并建议
        todo_docs = self.doc_categories["todo"]
        if len(todo_docs) > 2:
            recommendations.append({
                "priority": "MEDIUM",
                "category": "合并",
                "action": f"将 {len(todo_docs)} 个 TODO 文档合并为单一 TODO.md",
                "files": todo_docs
            })
            print(f"  🔗 MEDIUM: 合并 {len(todo_docs)} 个 TODO 文档")

        # 4. 临时文件清理建议
        temp_files = [
            "test_amp.db", "test_amp.db-shm", "test_amp.db-wal",
            "test_audit.db", "test_hive_memory.db-shm", "test_hive_memory.db-wal",
            "test_hive.db-shm", "test_hive.db-wal", "age_alerts.db"
        ]
        existing_temp = [f for f in temp_files if (self.root_dir / f).exists()]
        if existing_temp:
            recommendations.append({
                "priority": "LOW",
                "category": "清理",
                "action": f"清理 {len(existing_temp)} 个临时数据库文件",
                "files": existing_temp
            })
            print(f"  🧹 LOW: 清理 {len(existing_temp)} 个临时文件")

        # 5. INDEX.md 缺失建议
        missing_index = []
        for dir_name, dir_info in self.report["subdirs"].items():
            if not dir_info.get("has_index", False):
                missing_index.append(dir_name)

        if missing_index:
            recommendations.append({
                "priority": "MEDIUM",
                "category": "文档",
                "action": f"为 {len(missing_index)} 个目录创建 INDEX.md",
                "files": missing_index
            })
            print(f"  📝 MEDIUM: 为 {len(missing_index)} 个目录创建 INDEX.md")

        self.report["recommendations"] = recommendations
        print(f"\n  总计: {len(recommendations)} 条建议")
        print()

    def generate_report(self):
        """生成治理报告"""
        print("📊 生成治理报告...")
        print("-" * 80)

        # 保存 JSON 报告
        report_path = self.root_dir / "DOCUMENT_GOVERNANCE_REPORT.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(self.report, f, indent=2, ensure_ascii=False)

        print(f"  ✓ JSON 报告: {report_path}")

        # 生成 Markdown 报告
        self.generate_markdown_report()

        print()
        print("=" * 80)
        print("✅ 文档治理完成")
        print("=" * 80)

    def generate_markdown_report(self):
        """生成 Markdown 报告"""
        report_md = self.root_dir / "DOCUMENT_GOVERNANCE_REPORT.md"

        content = f"""---
Type: Governance Report
Status: COMPLETE
Date: {datetime.now().strftime('%Y-%m-%d')}
Version: 1.0.0
---

# 📚 文档治理报告

## 📋 执行摘要

**治理时间**: {self.report['timestamp']}
**根目录文档**: {len(self.report['root_docs'])} 个
**一级子目录**: {len(self.report['subdirs'])} 个
**发现问题**: {len(self.report['issues'])} 个
**治理建议**: {len(self.report['recommendations'])} 条

---

## 📄 根目录文档分析

### 文档分类

"""

        # 添加文档分类
        for category, docs in self.doc_categories.items():
            if docs and category not in ["temp"]:
                content += f"\n**{category}** ({len(docs)} 个):\n"
                for doc in docs[:10]:  # 最多显示10个
                    content += f"- {doc}\n"

        # 添加问题列表
        if self.report['issues']:
            content += "\n---\n\n## ⚠️ 发现的问题\n\n"
            for i, issue in enumerate(self.report['issues'], 1):
                content += f"{i}. {issue}\n"

        # 添加建议
        if self.report['recommendations']:
            content += "\n---\n\n## 💡 治理建议\n\n"
            for rec in self.report['recommendations']:
                content += f"\n### {rec['priority']}: {rec['category']}\n\n"
                content += f"**行动**: {rec['action']}\n\n"
                if 'files' in rec and len(rec['files']) <= 10:
                    content += "**涉及文件**:\n"
                    for f in rec['files']:
                        content += f"- {f}\n"
                elif 'files' in rec:
                    content += f"**涉及文件**: {len(rec['files'])} 个\n"

        # 添加子目录状态
        content += "\n---\n\n## 📁 一级子目录状态\n\n"
        content += "| 目录 | 文件数 | Markdown | INDEX | README |\n"
        content += "|------|--------|----------|-------|--------|\n"

        for dir_name, dir_info in sorted(self.report['subdirs'].items()):
            index_status = "✅" if dir_info.get('has_index') else "❌"
            readme_status = "✅" if dir_info.get('has_readme') else "❌"
            content += f"| {dir_name} | {dir_info['file_count']} | {dir_info['md_count']} | {index_status} | {readme_status} |\n"

        content += "\n---\n\n## 📊 统计摘要\n\n"
        content += f"- 根目录 Markdown 文件: {len(self.report['root_docs'])} 个\n"
        content += f"- AGE 总结文档: {len(self.doc_categories['age_summaries'])} 个\n"
        content += f"- 工作总结文档: {len(self.doc_categories['work_summaries'])} 个\n"
        content += f"- TODO 文档: {len(self.doc_categories['todo'])} 个\n"
        content += f"- 需要 INDEX.md 的目录: {sum(1 for d in self.report['subdirs'].values() if not d.get('has_index'))} 个\n"

        content += "\n---\n\n*报告生成时间: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "*\n"

        with open(report_md, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"  ✓ Markdown 报告: {report_md}")


def main():
    """主函数"""
    root_dir = Path(__file__).parent
    governor = DocumentGovernor(root_dir)
    governor.run_governance()


if __name__ == "__main__":
    main()
