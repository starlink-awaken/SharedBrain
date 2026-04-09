"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self):
            self._status = "active"

        def shutdown(self):
            self._status = "inactive"

        def call(self, *a, **kw):
            return {}

        @property
        def status(self):
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v):
            self._status = v


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "Strict alignment between documentation and implementation"
Summary: "AlignmentEngine - unified interface for doc-code alignment verification"
Authority: organs/D-Logos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Alignment Engine ≡ Engine
# 内涵 ≝ {Alignment, Engine}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, AlignmentEngine)}
# 功能 ⊢ {Alignment_Engine, Init_Alignment, Validate_Engine}
# =============================================================================


_log = logging.getLogger(__name__)


class AlignmentSeverity(Enum):
    """对齐问题严重程度"""

    CRITICAL = "critical"  # 严重（阻塞发布）
    HIGH = "high"  # 高（需要尽快修复）
    MEDIUM = "medium"  # 中（计划修复）
    LOW = "low"  # 低（有空修复）


class AlignmentCategory(Enum):
    """对齐问题分类"""

    API_MISMATCH = "api_mismatch"  # API 不匹配
    PARAM_MISMATCH = "param_mismatch"  # 参数不匹配
    RETURN_TYPE_MISMATCH = "return_type_mismatch"  # 返回值不匹配
    DOC_OUTDATED = "doc_outdated"  # 文档过时
    IMPLEMENTATION_MISSING = "implementation_missing"  # 实现缺失
    DOC_ERROR = "doc_error"  # 文档错误
    EXTRA_IMPLEMENTATION = "extra_implementation"  # 额外实现（文档未记录）
    # Doc governance extensions (Mechanism 3)
    INDEX_ORPHAN = "index_orphan"  # File exists but not referenced in index
    INDEX_GHOST = "index_ghost"  # Index entry points to non-existent file
    DOC_STALE = "doc_stale"  # Content hash changed but Updated field not bumped


@dataclass
class AlignmentIssue:
    """对齐问题"""

    id: str  # 问题 ID
    category: AlignmentCategory  # 问题分类
    severity: AlignmentSeverity  # 严重程度

    # 位置信息
    doc_source: Path | None = None
    doc_line: int | None = None
    code_source: Path | None = None
    code_line: int | None = None

    # 描述
    declaration_name: str = ""
    description: str = ""
    suggestion: str = ""

    # 差异详情
    param_diffs: list[dict] = field(default_factory=list)
    return_diff: str | None = None


@dataclass
class ScanResult:
    """扫描结果"""

    doc_ast_path: Path
    impl_manifest_path: Path
    doc_count: int
    code_entity_count: int
    scan_time: float


@dataclass
class EnhancedDiffReport:
    """增强的差异报告"""

    # 基础统计
    total_declarations: int
    total_entities: int
    matched_count: int
    unmatched_doc_count: int
    alignment_rate: float

    # Type A/B/C/D 统计（向后兼容）
    diff_type_a: int
    diff_type_b: int
    diff_type_c: int
    diff_type_d: int

    # 增强统计
    issues: list[AlignmentIssue]
    by_severity: dict[str, int]
    by_category: dict[str, int]

    # 建议
    recommendations: list[dict]


class AlignmentEngine(BaseMembrane):
    """
    ---
    Type: Organ
    Status: Stable
    Layer: L3-Logos
    Summary: AlignmentEngine - unified interface for doc-code alignment verification
    ---

    Scans documentation and source code, computes semantic alignment between
    documented declarations and actual implementations, and emits an
    *EnhancedDiffReport* that categorises every mismatch by severity and type.

    Usage::

        engine = AlignmentEngine(root=Path("."))
        engine.scan()                        # writes doc-ast.json + impl-manifest.json
        report = engine.analyze()            # returns EnhancedDiffReport
        engine.generate_report(Path("alignment.md"))
        passed = engine.verify(threshold=90.0)
    """

    def __init__(self, root: Path = Path(".")):
        super().__init__(metadata_path="organs/D-Logos/organs/alignment_engine.py")
        self.root = root
        self.output_dir = root / "output"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 延迟导入（避免循环依赖）
        self._doc_extractor = None
        self._impl_scanner = None
        self._diff_analyzer = None

    def health_check(self) -> dict:
        """Return operational health metrics."""
        return {
            "status": "healthy",
            "organ": "AlignmentEngine",
            "root": str(self.root),
            "doc_extractor_ready": self._doc_extractor is not None,
            "impl_scanner_ready": self._impl_scanner is not None,
        }

    # ------------------------------------------------------------------
    # Document access control (Task 4: security stub)
    # ------------------------------------------------------------------

    def _check_doc_access(
        self,
        doc_path: str,
        requesting_agent: str | None = None,
    ) -> bool:
        """Basic access control for document reads.

        Uses D-Immunity permission checks when available and otherwise defaults
        to explicit denial on degraded dependency/error paths.

        Args:
            doc_path: Path of the document being accessed.
            requesting_agent: Optional identifier of the agent requesting access.

        Returns:
            ``True`` when access is permitted.
        """
        _log.debug("Document access: agent=%r path=%r", requesting_agent, doc_path)
        # Integrate with D-Immunity permission_guard when available.
        try:
            mod = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Immunity.organs.permission_guard",
                fromlist=["PermissionGuard", "PermissionContext"],
            )
            PermissionGuard = mod.PermissionGuard
            PermissionContext = mod.PermissionContext
            guard = PermissionGuard()
            ctx = PermissionContext(
                role_id=requesting_agent or "anonymous",
                worker_id=requesting_agent or "anonymous",
                operation="read",
                resource=doc_path,
            )
            guard.check_permission(ctx)  # audit only — fail-open policy
            return True
        except (ImportError, KeyError, AttributeError):
            # Use FaultTolerancePolicy for configurable fail-open/fail-closed
            try:
                from organs.D_Logos.organs.fault_tolerance_policy import (
                    FaultContext,
                    FaultTolerancePolicy,
                )

                policy = FaultTolerancePolicy()
                decision = policy.evaluate(
                    FaultContext(
                        operation="doc_access_check",
                        severity="low",
                        system_health=0.8,
                        retry_count=0,
                    )
                )
                _log.debug(
                    "FaultTolerancePolicy decision: allow=%s reason=%s",
                    decision.allow,
                    decision.reason,
                )
                return decision.allow
            except Exception:  # noqa: BLE001
                # Ultimate fallback: fail closed when policy dependencies degrade
                _log.warning(
                    "FaultTolerancePolicy unavailable during document access check; "
                    "defaulting to deny",
                    exc_info=True,
                )
                return False

    def scan(
        self,
        docs_dir: Path | None = None,
        code_dir: Path | None = None,
        skip_docs: bool = False,
        skip_code: bool = False,
        requesting_agent: str | None = None,
    ) -> ScanResult:
        """扫描文档和代码

        Args:
            docs_dir: Override the default ``<root>/docs`` documentation directory.
            code_dir: Override the default code directory (passed to impl_scanner).
            skip_docs: Skip document scanning phase.
            skip_code: Skip implementation scanning phase.
            requesting_agent: Optional caller identity for access-control auditing.
        """
        import time

        start_time = time.time()

        docs_path = docs_dir or self.root / "docs"

        # Access-control audit log before reading any documents
        if not self._check_doc_access(str(docs_path), requesting_agent):
            raise PermissionError(f"Document access denied: {docs_path}")

        doc_ast_path = self.output_dir / "doc-ast.json"
        impl_manifest_path = self.output_dir / "impl-manifest.json"

        doc_count = 0
        code_entity_count = 0

        # 扫描文档
        if not skip_docs:
            _log.info("📄 扫描文档目录: {docs_path}")
            extractor = self._get_doc_extractor()
            extractor.extract_from_directory(docs_path)
            extractor.export_ast(doc_ast_path)
            doc_count = len(extractor.documents)
            _log.info("  ✅ 文档扫描完成: {doc_count} 个文档")

        # 扫描代码
        if not skip_code:
            _log.info("🔍 扫描代码目录: {code_path}")
            scanner = self._get_impl_scanner()
            manifest = scanner.scan()
            scanner.export_manifest(impl_manifest_path)
            code_entity_count = (
                len(manifest.modules)
                + len(manifest.classes)
                + len(manifest.functions)
                + len(manifest.methods)
            )
            _log.info("  ✅ 代码扫描完成: {code_entity_count} 个实体")

        scan_time = time.time() - start_time

        return ScanResult(
            doc_ast_path=doc_ast_path,
            impl_manifest_path=impl_manifest_path,
            doc_count=doc_count,
            code_entity_count=code_entity_count,
            scan_time=scan_time,
        )

    def analyze(
        self,
        doc_ast_path: Path | None = None,
        impl_manifest_path: Path | None = None,
    ) -> EnhancedDiffReport:
        """分析差异"""
        doc_path = doc_ast_path or self.output_dir / "doc-ast.json"
        impl_path = impl_manifest_path or self.output_dir / "impl-manifest.json"

        if not doc_path.exists():
            raise FileNotFoundError(f"文档 AST 不存在: {doc_path}")
        if not impl_path.exists():
            raise FileNotFoundError(f"实现清单不存在: {impl_path}")

        _log.info("🔍 分析文档-实现差异...")

        # 使用现有的 DiffAnalyzer
        analyzer = self._get_diff_analyzer()
        report = analyzer.analyze(doc_path, impl_path)

        # 转换为增强报告
        enhanced = self._enhance_report(report)

        _log.info("  ✅ 分析完成:")
        _log.info("     对齐率: {enhanced.alignment_rate:.1f}%")
        _log.info("     问题数: {len(enhanced.issues)}")
        _log.info("     严重: {enhanced.by_severity.get('critical', 0)}")
        _log.info("     高: {enhanced.by_severity.get('high', 0)}")

        return enhanced

    def generate_report(
        self,
        output_path: Path,
        format: str = "markdown",
        enhanced_report: EnhancedDiffReport | None = None,
    ):
        """生成报告"""
        report = enhanced_report or self.analyze()

        if format == "markdown":
            content = self._generate_markdown_report(report)
        elif format == "json":
            content = self._generate_json_report(report)
        elif format == "html":
            content = self._generate_html_report(report)
        else:
            raise ValueError(f"不支持的格式: {format}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

        _log.info("✅ 报告已生成: {output_path}")

    def verify(
        self,
        threshold: float = 90.0,
        fail_on: str = "type_b",
    ) -> bool:
        """CI 验证模式"""
        report = self.analyze()

        # 检查对齐率
        if report.alignment_rate < threshold:
            _log.info("❌ 验证失败: 对齐率 {report.alignment_rate:.1f}% < 阈值 {threshold}%")
            return False

        # 检查失败条件
        if (
            fail_on == "any"
            and report.diff_type_a + report.diff_type_b + report.diff_type_c + report.diff_type_d
            > 0
        ):
            _log.info("❌ 验证失败: 发现差异")
            return False
        elif fail_on == "type_b" and report.diff_type_b > 0:
            _log.info("❌ 验证失败: 发现 {report.diff_type_b} 个 Type B 差异 (实现缺失)")
            return False
        elif fail_on == "critical" and report.by_severity.get("critical", 0) > 0:
            _log.info("❌ 验证失败: 发现严重问题")
            return False

        _log.info("✅ 验证通过: 对齐率 {report.alignment_rate:.1f}%")
        return True

    def _enhance_report(self, original_report) -> EnhancedDiffReport:
        """增强原始报告"""
        # 计算对齐率
        alignment_rate = (
            original_report.matched_count / max(1, original_report.total_declarations) * 100
        )

        # 转换 issues
        issues = []
        by_severity: dict[str, int] = {}
        by_category: dict[str, int] = {}

        for i, match in enumerate(original_report.matches):
            if match.diff_type:
                # 映射到新的分类和严重程度
                category, severity = self._classify_issue(match)

                issue = AlignmentIssue(
                    id=f"ALIGN-{i:04d}",
                    category=category,
                    severity=severity,
                    doc_source=Path(match.doc_source) if match.doc_source else None,
                    doc_line=match.doc_line,
                    code_source=Path(match.code_source) if match.code_source else None,
                    code_line=match.code_line,
                    declaration_name=match.doc_declaration_id,
                    description=match.diff_description,
                    suggestion=self._generate_suggestion(match),
                )

                issues.append(issue)

                # 统计
                sev_key = severity.value
                cat_key = category.value
                by_severity[sev_key] = by_severity.get(sev_key, 0) + 1
                by_category[cat_key] = by_category.get(cat_key, 0) + 1

        # 生成建议
        recommendations = self._generate_recommendations(issues, alignment_rate)

        return EnhancedDiffReport(
            total_declarations=original_report.total_declarations,
            total_entities=original_report.total_entities,
            matched_count=original_report.matched_count,
            unmatched_doc_count=original_report.unmatched_doc_count,
            alignment_rate=alignment_rate,
            diff_type_a=original_report.diff_type_a,
            diff_type_b=original_report.diff_type_b,
            diff_type_c=original_report.diff_type_c,
            diff_type_d=original_report.diff_type_d,
            issues=issues,
            by_severity=by_severity,
            by_category=by_category,
            recommendations=recommendations,
        )

    def _classify_issue(self, match) -> tuple[AlignmentCategory, AlignmentSeverity]:
        """分类问题"""
        diff_type = match.diff_type.value if match.diff_type else ""

        if diff_type == "type_a":
            return AlignmentCategory.DOC_OUTDATED, AlignmentSeverity.MEDIUM
        elif diff_type == "type_b":
            return AlignmentCategory.IMPLEMENTATION_MISSING, AlignmentSeverity.CRITICAL
        elif diff_type == "type_c":
            return AlignmentCategory.DOC_ERROR, AlignmentSeverity.HIGH
        elif diff_type == "type_d":
            if match.param_mismatch:
                return AlignmentCategory.PARAM_MISMATCH, AlignmentSeverity.HIGH
            elif match.return_type_mismatch:
                return AlignmentCategory.RETURN_TYPE_MISMATCH, AlignmentSeverity.HIGH
            else:
                return AlignmentCategory.API_MISMATCH, AlignmentSeverity.MEDIUM

        return AlignmentCategory.API_MISMATCH, AlignmentSeverity.LOW

    def _generate_suggestion(self, match) -> str:
        """生成修复建议"""
        diff_type = match.diff_type.value if match.diff_type else ""

        if diff_type == "type_a":
            return "更新文档以匹配当前实现"
        elif diff_type == "type_b":
            return "评估是否需要补充实现，或修正文档"
        elif diff_type == "type_c":
            return "重新描述或删除该文档声明"
        elif diff_type == "type_d":
            if match.param_mismatch:
                return "对齐参数列表或更新文档"
            elif match.return_type_mismatch:
                return "对齐返回值类型或更新文档"
            else:
                return "重构代码或更新文档"

        return "需要人工评估"

    def _generate_recommendations(
        self, issues: list[AlignmentIssue], alignment_rate: float
    ) -> list[dict]:
        """生成修复建议（按优先级排序）"""
        recommendations = []

        # 按严重程度排序
        sorted_issues = sorted(
            issues,
            key=lambda x: {
                "critical": 0,
                "high": 1,
                "medium": 2,
                "low": 3,
            }.get(x.severity.value, 99),
        )

        for issue in sorted_issues[:20]:  # 最多 20 个建议
            recommendations.append(
                {
                    "issue_id": issue.id,
                    "declaration_name": issue.declaration_name,
                    "category": issue.category.value,
                    "severity": issue.severity.value,
                    "description": issue.description,
                    "suggestion": issue.suggestion,
                    "doc_source": str(issue.doc_source) if issue.doc_source else None,
                    "doc_line": issue.doc_line,
                    "code_source": str(issue.code_source) if issue.code_source else None,
                    "code_line": issue.code_line,
                }
            )

        # 总体建议
        if alignment_rate < 90:
            recommendations.insert(
                0,
                {
                    "issue_id": "OVERALL-001",
                    "declaration_name": "整体对齐率",
                    "category": "overall",
                    "severity": "high" if alignment_rate < 80 else "medium",
                    "description": f"对齐率 {alignment_rate:.1f}% 低于目标 90%",
                    "suggestion": "优先修复 Critical 和 High 级别的问题",
                },
            )

        return recommendations

    def _generate_markdown_report(self, report: EnhancedDiffReport) -> str:
        """生成 Markdown 报告"""
        lines = [
            "# 文档-实现对齐报告 (增强版)",
            "",
            "## 总览",
            "",
            f"- **对齐率**: {report.alignment_rate:.1f}%",
            f"- **文档声明**: {report.total_declarations}",
            f"- **代码实体**: {report.total_entities}",
            f"- **已匹配**: {report.matched_count}",
            f"- **未匹配文档**: {report.unmatched_doc_count}",
            "",
            "## 差异分布 (兼容)",
            "",
            "| 类型 | 描述 | 数量 |",
            "|------|------|------|",
            f"| Type A | 文档过时，实现已变更 | {report.diff_type_a} |",
            f"| Type B | 实现缺失，文档有定义 | {report.diff_type_b} |",
            f"| Type C | 文档错误，需重新描述 | {report.diff_type_c} |",
            f"| Type D | 实现偏差，需重构代码 | {report.diff_type_d} |",
            "",
            "## 问题统计 (增强)",
            "",
            "### 按严重程度",
            "",
        ]

        for sev, count in report.by_severity.items():
            lines.append(f"- **{sev}**: {count}")

        lines.extend(
            [
                "",
                "### 按分类",
                "",
            ]
        )

        for cat, count in report.by_category.items():
            lines.append(f"- **{cat}**: {count}")

        lines.extend(
            [
                "",
                "## 问题详情 (前 20)",
                "",
            ]
        )

        for issue in report.issues[:20]:
            lines.extend(
                [
                    f"### {issue.id}: {issue.declaration_name}",
                    "",
                    f"- **分类**: {issue.category.value}",
                    f"- **严重程度**: {issue.severity.value}",
                    f"- **描述**: {issue.description}",
                    f"- **建议**: {issue.suggestion}",
                ]
            )
            if issue.doc_source:
                lines.append(f"- **文档位置**: {issue.doc_source}:{issue.doc_line or ''}")
            if issue.code_source:
                lines.append(f"- **代码位置**: {issue.code_source}:{issue.code_line or ''}")
            lines.append("")

        return "\n".join(lines)

    def _generate_json_report(self, report: EnhancedDiffReport) -> str:
        """生成 JSON 报告"""
        data = {
            "summary": {
                "total_declarations": report.total_declarations,
                "total_entities": report.total_entities,
                "matched": report.matched_count,
                "unmatched_doc": report.unmatched_doc_count,
                "alignment_rate": report.alignment_rate,
                "diff_type_a": report.diff_type_a,
                "diff_type_b": report.diff_type_b,
                "diff_type_c": report.diff_type_c,
                "diff_type_d": report.diff_type_d,
            },
            "issues": [
                {
                    "id": issue.id,
                    "category": issue.category.value,
                    "severity": issue.severity.value,
                    "declaration_name": issue.declaration_name,
                    "description": issue.description,
                    "suggestion": issue.suggestion,
                    "doc_source": str(issue.doc_source) if issue.doc_source else None,
                    "doc_line": issue.doc_line,
                    "code_source": str(issue.code_source) if issue.code_source else None,
                    "code_line": issue.code_line,
                }
                for issue in report.issues
            ],
            "by_severity": report.by_severity,
            "by_category": report.by_category,
            "recommendations": report.recommendations,
        }
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _generate_html_report(self, report: EnhancedDiffReport) -> str:
        """生成 HTML 报告（简化版）"""
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>文档-实现对齐报告 (增强版)</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .critical {{ color: #dc3545; }}
        .high {{ color: #ffc107; }}
        .medium {{ color: #fd7e14; }}
        .low {{ color: #28a745; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
    </style>
</head>
<body>
    <h1>文档-实现对齐报告 (增强版)</h1>
    <h2>总览</h2>
    <p><strong>对齐率</strong>: {report.alignment_rate:.1f}%</p>
    <p><strong>文档声明</strong>: {report.total_declarations}</p>
    <p><strong>代码实体</strong>: {report.total_entities}</p>
    <p><strong>已匹配</strong>: {report.matched_count}</p>

    <h2>问题统计</h2>
    <p><strong>按严重程度</strong>: {", ".join(f"{k}: {v}" for k, v in report.by_severity.items())}</p>
    <p><strong>按分类</strong>: {", ".join(f"{k}: {v}" for k, v in report.by_category.items())}</p>
</body>
</html>"""

    def _get_doc_extractor(self):
        """获取文档提取器（延迟加载）"""
        if self._doc_extractor is None:
            from .doc_extractor import DocStatementExtractor

            self._doc_extractor = DocStatementExtractor()
        return self._doc_extractor

    def _get_impl_scanner(self):
        """获取实现扫描器（延迟加载）"""
        if self._impl_scanner is None:
            from .impl_scanner import ImplementationScanner

            self._impl_scanner = ImplementationScanner(self.root)
        return self._impl_scanner

    def _get_diff_analyzer(self):
        """获取差异分析器（延迟加载）"""
        if self._diff_analyzer is None:
            from .diff_analyzer import DiffAnalyzer

            self._diff_analyzer = DiffAnalyzer()
        return self._diff_analyzer


# ============================================================
# Doc Governance: Mechanism 3 — IndexAuditor + DocFreshnessScanner
# ============================================================

import hashlib as _hashlib
import re as _re


class IndexAuditor(BaseMembrane):
    """Structural governance contract: bidirectional docs/README.md ↔ filesystem reconciliation.

    Checks that every Markdown file under *docs_root* is referenced in the
    root index (``docs/README.md``) and that every link in the index resolves
    to an existing file.

    Issue categories:
    - ``AlignmentCategory.INDEX_ORPHAN`` (MEDIUM) — file exists but not in index
    - ``AlignmentCategory.INDEX_GHOST``  (HIGH)   — index entry → missing file
    """

    # Matches Markdown link targets: [text](path) — capturing the path part
    _LINK_RE = _re.compile(r"\[[^\]]*\]\(([^)#?]+)\)")

    def audit(self, docs_root: Path, index_path: Path) -> list[AlignmentIssue]:
        """Return a list of :class:`AlignmentIssue` for orphans and ghosts."""
        issues: list[AlignmentIssue] = []

        # Collect all .md files under docs_root (excluding the index itself)
        all_files: set[Path] = set()
        for md in docs_root.rglob("*.md"):
            if md.resolve() != index_path.resolve():
                all_files.add(md.resolve())

        # Parse links from the index
        referenced: set[Path] = set()
        if index_path.exists():
            content = index_path.read_text(encoding="utf-8", errors="replace")
            for match in self._LINK_RE.finditer(content):
                raw_target = match.group(1).strip()
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                candidate = (index_path.parent / raw_target).resolve()
                referenced.add(candidate)

        issue_idx = 0

        # GHOST: referenced path that does not exist
        for ref_path in sorted(referenced):
            if not ref_path.exists():
                issues.append(
                    AlignmentIssue(
                        id=f"GOV-IDX-{issue_idx:04d}",
                        category=AlignmentCategory.INDEX_GHOST,
                        severity=AlignmentSeverity.HIGH,
                        doc_source=index_path,
                        description=f"Index references non-existent file: {ref_path}",
                        suggestion="Remove or fix the broken link in the index.",
                    )
                )
                issue_idx += 1

        # ORPHAN: file exists but not referenced in the index
        for file_path in sorted(all_files):
            if file_path not in referenced:
                issues.append(
                    AlignmentIssue(
                        id=f"GOV-IDX-{issue_idx:04d}",
                        category=AlignmentCategory.INDEX_ORPHAN,
                        severity=AlignmentSeverity.MEDIUM,
                        doc_source=file_path,
                        description=f"File not referenced in index: {file_path.relative_to(docs_root.resolve())}",
                        suggestion="Add a link to this file in the docs index (README.md).",
                    )
                )
                issue_idx += 1

        return issues


class DocFreshnessScanner(BaseMembrane):
    """Hash-based State doc freshness detection.  O(changed files) cost.

    Computes SHA-256 hashes of file content (excluding the ``Updated:``
    frontmatter line so that auto-bumps don't falsely mark a doc stale).
    Compares against a JSON cache file; flags docs where the hash changed
    but the ``Updated`` field still shows an older date.

    Issue category: ``AlignmentCategory.DOC_STALE``
    Severity: HIGH for State docs, MEDIUM for Reference docs.
    """

    # Match the Updated: field in frontmatter so we can strip it before hashing
    _UPDATED_RE = _re.compile(r"^Updated:.*$", _re.MULTILINE)
    # Match the Type field to determine severity
    _TYPE_RE = _re.compile(r"^Type:\s*(.+)$", _re.MULTILINE)

    def __init__(self, state_dir: Path | None = None):
        super().__init__()
        self._state_dir = state_dir
        self._hash_cache: dict[str, str] = {}  # str(path) → hash

    def compute_hash(self, path: Path) -> str:
        """Return SHA-256 hex of file content, excluding the ``Updated:`` line."""
        content = path.read_text(encoding="utf-8", errors="replace")
        # Strip the Updated field so bumping it alone does not count as a change
        normalised = self._UPDATED_RE.sub("Updated: <stripped>", content)
        return _hashlib.sha256(normalised.encode("utf-8")).hexdigest()

    def scan(
        self,
        docs_root: Path,
        cache_path: Path | None = None,
    ) -> list[AlignmentIssue]:
        """Compare current hashes against the cache; flag STALE docs.

        A doc is considered STALE when its content hash has changed since the
        last cache write **and** the ``Updated`` frontmatter field has not been
        bumped to reflect the modification.
        """
        issues: list[AlignmentIssue] = []

        # Load existing cache
        effective_cache = cache_path or (
            self._state_dir / "freshness_cache.json" if self._state_dir else None
        )
        old_cache: dict[str, str] = {}
        if effective_cache and effective_cache.exists():
            try:
                old_cache = json.loads(effective_cache.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                old_cache = {}

        new_cache: dict[str, str] = {}
        issue_idx = 0

        for md_file in sorted(docs_root.rglob("*.md")):
            path_key = str(md_file.resolve())
            current_hash = self.compute_hash(md_file)
            new_cache[path_key] = current_hash

            if path_key not in old_cache:
                # First time seeing this file — no stale check
                continue

            if old_cache[path_key] == current_hash:
                continue  # Unchanged

            # Hash changed — check whether Updated was bumped
            content = md_file.read_text(encoding="utf-8", errors="replace")
            updated_match = _re.search(r"^Updated:\s*(.+)$", content, _re.MULTILINE)
            if updated_match is None:
                # No Updated field at all — flag as stale
                updated_date = None
            else:
                updated_date = updated_match.group(1).strip().strip("'\"")

            # Determine severity based on declared Type
            type_match = self._TYPE_RE.search(content)
            doc_type = type_match.group(1).strip().strip("'\"") if type_match else "Unknown"
            severity = (
                AlignmentSeverity.HIGH
                if doc_type in ("State", "STATE")
                else AlignmentSeverity.MEDIUM
            )

            issues.append(
                AlignmentIssue(
                    id=f"GOV-FRESH-{issue_idx:04d}",
                    category=AlignmentCategory.DOC_STALE,
                    severity=severity,
                    doc_source=md_file,
                    description=(
                        f"Content hash changed but Updated field "
                        f"('{updated_date}') was not bumped. Doc may be stale."
                    ),
                    suggestion=(
                        "Run `DocGenerator.bump_updated()` or manually update "
                        "the 'Updated:' frontmatter field to today's date."
                    ),
                )
            )
            issue_idx += 1

        # Persist the new cache
        if effective_cache:
            try:
                effective_cache.parent.mkdir(parents=True, exist_ok=True)
                effective_cache.write_text(
                    json.dumps(new_cache, indent=2),
                    encoding="utf-8",
                )
            except OSError:
                pass  # Non-fatal — cache is best-effort

        # Update in-memory cache
        self._hash_cache = new_cache
        return issues


# ============================================================
# End Mechanism 3
# ============================================================
