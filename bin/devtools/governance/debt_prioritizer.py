from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for debt_prioritizer.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Debt Prioritizer ≡ Module
# 内涵 ≝ {Debt, Prioritizer}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DebtPrioritizer)}
# 功能 ⊢ {Debt_Prioritizer, Init_Debt, Validate_Prioritizer}
# =============================================================================


"""
技术债务优先级评估工具

使用定量方法评估技术债务的优先级，帮助团队决定还债顺序。

优先级公式:
Priority = (Impact × 0.35) + (Risk × 0.25) + (Urgency × 0.25) + (Visibility × 0.15)
"""

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

import click

DEFAULT_DEBT_REGISTER = "docs/25-implementation/milestones/tech-debt-tracker.md"


class DebtCategory(Enum):
    """债务类别"""

    ARCHITECTURE = "architecture"
    CODE_QUALITY = "code_quality"
    TEST = "test"
    DOCUMENTATION = "documentation"
    SECURITY = "security"
    PERFORMANCE = "performance"
    TOOLING = "tooling"


class DebtStatus(Enum):
    """债务状态"""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PARTIAL = "partial"
    RESOLVED = "resolved"
    WONT_FIX = "wont_fix"


class UrgencyLevel(Enum):
    """紧急程度"""

    CRITICAL = 4  # 关键 - 立即处理
    HIGH = 3  # 高 - 本迭代
    MEDIUM = 2  # 中 - 下迭代
    LOW = 1  # 低 - backlog


class SsotParseState(Enum):
    """SSOT 解析状态"""

    NO_TABLE = "no_table"
    INVALID = "invalid"
    VALID = "valid"


@dataclass
class TechnicalDebt:
    """技术债务条目"""

    id: str
    title: str
    category: str
    description: str
    status: str
    priority: str

    # 评估维度
    impact_score: float = 0.0  # 1-10
    risk_score: float = 0.0  # 1-10
    urgency_score: float = 0.0  # 1-10
    visibility_score: float = 0.0  # 1-10

    # 估计
    estimated_cost: float = 0.0  # 人天
    target_date: str | None = None
    owner: str | None = None

    # 元数据
    created_date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    related_links: list[str] = field(default_factory=list)

    # 计算字段
    priority_score: float = field(default=0.0, init=False)

    def calculate_priority(self) -> float:
        """
        计算优先级分数

        公式:
        Priority = (Impact × 0.35) + (Risk × 0.25) + (Urgency × 0.25) + (Visibility × 0.15)

        归一化到 0-100 分
        """
        self.priority_score = (
            self.impact_score * 0.35
            + self.risk_score * 0.25
            + self.urgency_score * 0.25
            + self.visibility_score * 0.15
        ) * 10  # 归一化到 0-100

        return self.priority_score

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TechnicalDebt:
        """从字典创建债务对象"""
        return cls(
            id=data.get("id", ""),
            title=data.get("title", ""),
            category=data.get("category", DebtCategory.CODE_QUALITY.value),
            description=data.get("description", ""),
            status=data.get("status", DebtStatus.OPEN.value),
            priority=data.get("priority", "P2"),
            impact_score=float(data.get("impact_score", 5.0)),
            risk_score=float(data.get("risk_score", 5.0)),
            urgency_score=float(data.get("urgency_score", 5.0)),
            visibility_score=float(data.get("visibility_score", 5.0)),
            estimated_cost=float(data.get("estimated_cost", 0.0)),
            target_date=data.get("target_date"),
            owner=data.get("owner"),
            created_date=data.get("created_date", datetime.now().strftime("%Y-%m-%d")),
            related_links=data.get("related_links", []),
        )

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "impact_score": self.impact_score,
            "risk_score": self.risk_score,
            "urgency_score": self.urgency_score,
            "visibility_score": self.visibility_score,
            "estimated_cost": self.estimated_cost,
            "priority_score": self.priority_score,
            "target_date": self.target_date,
            "owner": self.owner,
            "created_date": self.created_date,
            "related_links": self.related_links,
        }


class DebtPrioritizer:
    """
    债务优先级评估器
    """

    def __init__(self):
        self._debts: list[TechnicalDebt] = []

    def add_debt(self, debt: TechnicalDebt):
        """添加债务"""
        debt.calculate_priority()
        self._debts.append(debt)

    def load_from_markdown(self, markdown_path: str) -> int:
        """从 Markdown 登记册加载债务"""
        path = Path(markdown_path)
        if not path.exists():
            return 0

        self._debts = []
        content = path.read_text(encoding="utf-8")
        ssot_state, table_loaded = self._load_from_ssot_table(content)
        if ssot_state == SsotParseState.VALID:
            return table_loaded
        if ssot_state == SsotParseState.INVALID:
            return 0

        # 简单解析 Markdown 格式的债务登记册
        current_debt = None
        lines = content.split("\n")

        for line in lines:
            if line.startswith("### TD-"):
                # 新债务开始
                if current_debt:
                    self.add_debt(current_debt)

                title = line.replace("### ", "").strip()
                current_debt = TechnicalDebt(
                    id=title.split(":")[0].strip(),
                    title=title.split(":")[1].strip() if ":" in title else title,
                    category=DebtCategory.CODE_QUALITY.value,
                    description="",
                    status=DebtStatus.OPEN.value,
                    priority="P2",
                )

            elif current_debt and line.startswith("| **状态** |"):
                # 解析状态
                status = line.split("|")[1].strip()
                current_debt.status = status.lower()

            elif current_debt and line.startswith("| **优先级** |"):
                # 解析优先级
                priority = line.split("|")[1].strip()
                current_debt.priority = priority

            elif current_debt and line.startswith("| **类别** |"):
                # 解析类别
                category = line.split("|")[1].strip()
                current_debt.category = category.lower().replace("债务", "")

            elif current_debt and line.startswith("| **估计成本** |"):
                # 解析估计成本
                cost_str = line.split("|")[1].strip()
                try:
                    current_debt.estimated_cost = float(cost_str.replace("人天", "").strip())
                except ValueError:
                    pass

        # 添加最后一个债务
        if current_debt:
            self.add_debt(current_debt)

        return len(self._debts)

    @staticmethod
    def _normalize_status(raw_status: str) -> str | None:
        normalized = re.sub(r"[^A-Z0-9]+", "_", raw_status.upper()).strip("_")
        if not normalized:
            return None

        status_aliases = {
            "OPEN": DebtStatus.OPEN.value,
            "IN_PROGRESS": DebtStatus.IN_PROGRESS.value,
            "PARTIAL": DebtStatus.PARTIAL.value,
            "RESOLVED": DebtStatus.RESOLVED.value,
            "WONT_FIX": DebtStatus.WONT_FIX.value,
            "WONTFIX": DebtStatus.WONT_FIX.value,
            "WON_T_FIX": DebtStatus.WONT_FIX.value,
        }

        for token, canonical in status_aliases.items():
            if normalized == token or normalized.startswith(f"{token}_"):
                return canonical
        return None

    @staticmethod
    def _parse_ssot_header_cells(row: str) -> list[str]:
        return [cell.strip() for cell in row.strip().strip("|").split("|")]

    def _load_from_ssot_table(self, content: str) -> tuple[SsotParseState, int]:
        expected_header = ["ID", "描述", "来源", "优先级", "影响面", "状态"]
        table_row_pattern = re.compile(
            r"^\|\s*(TD-\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(P\d)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$"
        )

        loaded = 0
        in_active_section = False
        saw_active_section = False
        saw_table_header = False
        saw_table_divider = False
        saw_data_row = False
        seen_ids: set[str] = set()
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("## 活跃债务"):
                in_active_section = True
                saw_active_section = True
                continue
            if in_active_section and stripped.startswith("## "):
                break
            if not in_active_section:
                continue
            if stripped.startswith("|----"):
                if not saw_table_header:
                    self._debts = []
                    return SsotParseState.INVALID, 0
                saw_table_divider = True
                continue

            if stripped.startswith("| ID "):
                saw_table_header = True
                if self._parse_ssot_header_cells(stripped) != expected_header:
                    self._debts = []
                    return SsotParseState.INVALID, 0
                continue

            match = table_row_pattern.match(stripped)
            if stripped.startswith("|"):
                saw_data_row = True
                if not saw_table_header or not saw_table_divider:
                    self._debts = []
                    return SsotParseState.INVALID, 0
            if match is None:
                if stripped.startswith("|"):
                    self._debts = []
                    return SsotParseState.INVALID, 0
                continue

            debt_id, title, source, priority, impact, status_raw = match.groups()
            if not title.strip() or not source.strip() or not impact.strip():
                self._debts = []
                return SsotParseState.INVALID, 0
            if debt_id in seen_ids:
                self._debts = []
                return SsotParseState.INVALID, 0
            status = self._normalize_status(status_raw)
            if status is None:
                self._debts = []
                return SsotParseState.INVALID, 0
            self.add_debt(
                TechnicalDebt(
                    id=debt_id,
                    title=title,
                    category=DebtCategory.CODE_QUALITY.value,
                    description=f"来源: {source}; 影响面: {impact}",
                    status=status,
                    priority=priority,
                )
            )
            seen_ids.add(debt_id)
            loaded += 1

        if loaded > 0:
            return SsotParseState.VALID, loaded
        if saw_active_section:
            # Active SSOT section exists but contains no valid debt rows -> fail-close.
            if saw_table_header or saw_data_row:
                return SsotParseState.INVALID, 0
            return SsotParseState.INVALID, 0
        return SsotParseState.NO_TABLE, 0

    def get_ranked_debts(self) -> list[TechnicalDebt]:
        """获取排序后的债务列表"""
        return sorted(self._debts, key=lambda d: d.priority_score, reverse=True)

    def get_critical_debts(self, threshold: float = 70.0) -> list[TechnicalDebt]:
        """获取关键债务（优先级>=threshold）"""
        return [d for d in self._debts if d.priority_score >= threshold]

    def get_open_debts(self) -> list[TechnicalDebt]:
        """获取未解决的债务"""
        unresolved_statuses = {
            DebtStatus.OPEN.value,
            DebtStatus.IN_PROGRESS.value,
            DebtStatus.PARTIAL.value,
        }
        return [d for d in self._debts if d.status in unresolved_statuses]

    def get_total_cost(self, status_filter: str | None = None) -> float:
        """获取总成本估算"""
        if status_filter:
            return sum(d.estimated_cost for d in self._debts if d.status == status_filter)
        return sum(d.estimated_cost for d in self._debts)

    def generate_report(self, format: str = "text") -> str:
        """生成优先级报告"""
        if format == "json":
            return json.dumps(
                {
                    "summary": {
                        "total_debts": len(self._debts),
                        "total_cost": self.get_total_cost(),
                        "critical_count": len(self.get_critical_debts()),
                        "open_count": len(self.get_open_debts()),
                    },
                    "debts": [d.to_dict() for d in self.get_ranked_debts()],
                },
                indent=2,
                ensure_ascii=False,
            )

        # 文本格式
        lines = []
        lines.append("=" * 70)
        lines.append("TECHNICAL DEBT PRIORITY REPORT")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"Total Debts: {len(self._debts)}")
        lines.append(f"Total Estimated Cost: {self.get_total_cost():.1f} 人天")
        lines.append(f"Critical Debts (>=70): {len(self.get_critical_debts())}")
        lines.append(f"Open Debts: {len(self.get_open_debts())}")
        lines.append("")

        # 按状态汇总
        lines.append("Debts by Status:")
        for status in DebtStatus:
            count = len([d for d in self._debts if d.status == status.value])
            cost = self.get_total_cost(status.value)
            lines.append(f"  {status.value.upper()}: {count} (estimated {cost:.1f} 人天)")
        lines.append("")

        # Top 10 优先级债务
        lines.append("Top 10 Priority Debts:")
        lines.append("-" * 70)

        for i, debt in enumerate(self.get_ranked_debts()[:10], 1):
            lines.append(f"\n{i}. {debt.id}: {debt.title}")
            lines.append(f"   Category: {debt.category}")
            lines.append(f"   Status: {debt.status.upper()} | Priority: {debt.priority}")
            lines.append(f"   Priority Score: {debt.priority_score:.1f}")
            lines.append(
                f"   Scores: Impact={debt.impact_score}/10 | Risk={debt.risk_score}/10 | "
                f"Urgency={debt.urgency_score}/10 | Visibility={debt.visibility_score}/10"
            )
            lines.append(f"   Estimated Cost: {debt.estimated_cost} 人天")
            if debt.target_date:
                lines.append(f"   Target Date: {debt.target_date}")
            if debt.owner:
                lines.append(f"   Owner: {debt.owner}")
            if debt.related_links:
                lines.append(f"   Links: {', '.join(debt.related_links)}")

        lines.append("")
        lines.append("=" * 70)

        return "\n".join(lines)

    @staticmethod
    def _compute_sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def _normalize_residual_row(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": str(row.get("id", "")).strip(),
            "title": str(row.get("title", "")).strip(),
            "priority": str(row.get("priority", "")).strip(),
            "status": str(row.get("status", "")).strip(),
            "residual_reason": str(row.get("residual_reason", "none")).strip() or "none",
        }

    def _build_residual_baseline_diff_payload(
        self,
        *,
        baseline_residual_path: str,
        current_residual_payload: dict[str, Any],
        wave: str,
        lane: str,
        generated_at: str,
    ) -> dict[str, Any]:
        baseline_path = Path(baseline_residual_path)
        baseline_payload: dict[str, Any] = {}
        if baseline_path.exists():
            baseline_payload = json.loads(baseline_path.read_text(encoding="utf-8"))

        baseline_rows = [
            self._normalize_residual_row(row)
            for row in baseline_payload.get("residuals", [])
            if isinstance(row, dict)
        ]
        current_rows = [
            self._normalize_residual_row(row)
            for row in current_residual_payload.get("residuals", [])
            if isinstance(row, dict)
        ]
        baseline_rows = sorted(baseline_rows, key=lambda row: row["id"])
        current_rows = sorted(current_rows, key=lambda row: row["id"])

        baseline_map = {row["id"]: row for row in baseline_rows if row["id"]}
        current_map = {row["id"]: row for row in current_rows if row["id"]}
        baseline_ids = set(baseline_map)
        current_ids = set(current_map)

        resolved_ids = sorted(baseline_ids - current_ids)
        new_ids = sorted(current_ids - baseline_ids)
        unchanged_ids = sorted(
            debt_id
            for debt_id in (baseline_ids & current_ids)
            if baseline_map[debt_id] == current_map[debt_id]
        )
        changed_ids = sorted(
            debt_id
            for debt_id in (baseline_ids & current_ids)
            if baseline_map[debt_id] != current_map[debt_id]
        )

        return {
            "wave": wave,
            "lane": lane,
            "generated_at": generated_at,
            "baseline": {
                "path": baseline_path.as_posix(),
                "sha256": self._compute_sha256(baseline_path) if baseline_path.exists() else None,
                "residual_count": len(baseline_rows),
            },
            "current": {
                "residual_count": len(current_rows),
            },
            "summary": {
                "resolved_since_baseline_count": len(resolved_ids),
                "new_since_baseline_count": len(new_ids),
                "changed_since_baseline_count": len(changed_ids),
                "unchanged_since_baseline_count": len(unchanged_ids),
            },
            "resolved_since_baseline": [baseline_map[debt_id] for debt_id in resolved_ids],
            "new_since_baseline": [current_map[debt_id] for debt_id in new_ids],
            "changed_since_baseline": [
                {
                    "id": debt_id,
                    "baseline": baseline_map[debt_id],
                    "current": current_map[debt_id],
                }
                for debt_id in changed_ids
            ],
            "unchanged_since_baseline": [current_map[debt_id] for debt_id in unchanged_ids],
        }

    def _build_debt_zero_audit_payload(
        self, register_path: str, wave: str, lane: str, generated_at: str
    ) -> dict[str, Any]:
        status_counts: dict[str, int] = {}
        unresolved_statuses = {
            DebtStatus.OPEN.value,
            DebtStatus.IN_PROGRESS.value,
            DebtStatus.PARTIAL.value,
            DebtStatus.WONT_FIX.value,
        }
        debt_rows: list[dict[str, Any]] = []

        for debt in sorted(self._debts, key=lambda item: item.id):
            status_counts[debt.status] = status_counts.get(debt.status, 0) + 1
            is_residual = debt.status in unresolved_statuses
            debt_rows.append(
                {
                    "id": debt.id,
                    "title": debt.title,
                    "priority": debt.priority,
                    "status": debt.status,
                    "residual": is_residual,
                    "residual_reason": debt.status if is_residual else "none",
                }
            )

        register = Path(register_path)
        return {
            "wave": wave,
            "lane": lane,
            "generated_at": generated_at,
            "source": {
                "register_path": register.as_posix(),
                "register_sha256": self._compute_sha256(register) if register.exists() else None,
            },
            "summary": {
                "total_active": len(debt_rows),
                "residual_count": len([row for row in debt_rows if row["residual"]]),
                "resolved_count": len([row for row in debt_rows if row["status"] == DebtStatus.RESOLVED.value]),
                "status_counts": status_counts,
            },
            "debts": debt_rows,
        }

    def write_debt_zero_audit_artifacts(
        self,
        *,
        register_path: str,
        artifact_dir: str,
        wave: str,
        lane: str,
        residual_baseline_path: str | None = None,
    ) -> dict[str, str]:
        generated_at = datetime.now().astimezone().isoformat()
        output_dir = Path(artifact_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        report_path = output_dir / "debt_priority_report.json"
        report_path.write_text(self.generate_report("json") + "\n", encoding="utf-8")

        audit_payload = self._build_debt_zero_audit_payload(
            register_path=register_path,
            wave=wave,
            lane=lane,
            generated_at=generated_at,
        )
        audit_path = output_dir / "debt_zero_audit.json"
        audit_path.write_text(
            json.dumps(audit_payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        residual_rows = [row for row in audit_payload["debts"] if row["residual"]]
        residual_path = output_dir / "debt_zero_residuals.json"
        residual_path.write_text(
            json.dumps(
                {
                    "wave": wave,
                    "lane": lane,
                    "generated_at": generated_at,
                    "residual_count": len(residual_rows),
                    "residuals": residual_rows,
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )

        residual_diff_path: Path | None = None
        residual_diff_payload: dict[str, Any] | None = None
        if residual_baseline_path:
            residual_diff_path = output_dir / "residual_baseline_vs_current.json"
            residual_diff_payload = self._build_residual_baseline_diff_payload(
                baseline_residual_path=residual_baseline_path,
                current_residual_payload=json.loads(residual_path.read_text(encoding="utf-8")),
                wave=wave,
                lane=lane,
                generated_at=generated_at,
            )
            residual_diff_path.write_text(
                json.dumps(residual_diff_payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            audit_payload["residual_baseline_diff"] = {
                "path": residual_diff_path.as_posix(),
                "summary": residual_diff_payload["summary"],
            }
            audit_path.write_text(
                json.dumps(audit_payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

        artifacts = [
            {
                "path": report_path.as_posix(),
                "sha256": self._compute_sha256(report_path),
                "bytes": report_path.stat().st_size,
            },
            {
                "path": audit_path.as_posix(),
                "sha256": self._compute_sha256(audit_path),
                "bytes": audit_path.stat().st_size,
            },
            {
                "path": residual_path.as_posix(),
                "sha256": self._compute_sha256(residual_path),
                "bytes": residual_path.stat().st_size,
            },
        ]
        if residual_diff_path is not None:
            artifacts.append(
                {
                    "path": residual_diff_path.as_posix(),
                    "sha256": self._compute_sha256(residual_diff_path),
                    "bytes": residual_diff_path.stat().st_size,
                }
            )

        manifest_path = output_dir / "debt_zero_manifest.json"
        manifest = {
            "wave": wave,
            "lane": lane,
            "generated_at": generated_at,
            "artifacts": artifacts,
        }
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        validation_manifest_path = output_dir / "validation_manifest.json"
        validation_checks = [
            {"name": "debt_priority_report_exists", "pass": report_path.exists()},
            {"name": "debt_zero_audit_exists", "pass": audit_path.exists()},
            {"name": "debt_zero_residuals_exists", "pass": residual_path.exists()},
            {"name": "debt_zero_manifest_exists", "pass": manifest_path.exists()},
        ]
        if residual_baseline_path:
            validation_checks.append(
                {
                    "name": "residual_baseline_vs_current_exists",
                    "pass": residual_diff_path is not None and residual_diff_path.exists(),
                }
            )
        validation_manifest = {
            "wave": wave,
            "lane": lane,
            "generated_at": generated_at,
            "status": "pass" if all(check["pass"] for check in validation_checks) else "fail",
            "checks": validation_checks,
            "artifacts": artifacts,
            "manifest": {
                "path": manifest_path.as_posix(),
                "sha256": self._compute_sha256(manifest_path),
                "bytes": manifest_path.stat().st_size,
            },
        }
        if residual_diff_payload is not None:
            validation_manifest["residual_baseline_diff_summary"] = residual_diff_payload["summary"]
        validation_manifest_path.write_text(
            json.dumps(validation_manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        output_paths = {
            "report": report_path.as_posix(),
            "audit": audit_path.as_posix(),
            "residuals": residual_path.as_posix(),
            "manifest": manifest_path.as_posix(),
            "validation_manifest": validation_manifest_path.as_posix(),
        }
        if residual_diff_path is not None:
            output_paths["residual_baseline_vs_current"] = residual_diff_path.as_posix()
        return output_paths


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="技术债务优先级评估工具")
    parser.add_argument(
        "register_path",
        nargs="?",
        default=DEFAULT_DEBT_REGISTER,
        help=f"债务登记册路径 (default: {DEFAULT_DEBT_REGISTER})",
    )
    parser.add_argument(
        "--format", "-f", choices=["text", "json"], default="text", help="输出格式 (default: text)"
    )
    parser.add_argument("--output", "-o", help="输出文件路径 (default: stdout)")
    parser.add_argument("--add", action="store_true", help="添加新债务（交互模式）")
    parser.add_argument(
        "--emit-debt-zero-audit",
        action="store_true",
        help="生成 debt-zero 审计产物 (debt_zero_audit/residual/manifest JSON)",
    )
    parser.add_argument(
        "--audit-artifact-dir",
        default="analysis/wave8_evidence",
        help="debt-zero 审计产物输出目录 (default: analysis/wave8_evidence)",
    )
    parser.add_argument("--audit-wave", default="wave-8", help="审计所属 wave 标签")
    parser.add_argument("--audit-lane", default="lane-f", help="审计所属 lane 标签")
    parser.add_argument(
        "--residual-baseline-path",
        default=None,
        help="baseline residual JSON 路径，用于生成 residual_baseline_vs_current.json",
    )

    args = parser.parse_args()

    prioritizer = DebtPrioritizer()

    # 加载债务登记册
    prioritizer.load_from_markdown(args.register_path)

    if args.format == "json":
        report = prioritizer.generate_report("json")
    else:
        report = prioritizer.generate_report("text")

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        click.echo(f"Report written to {args.output}")
    else:
        click.echo(report)

    if args.emit_debt_zero_audit:
        artifact_paths = prioritizer.write_debt_zero_audit_artifacts(
            register_path=args.register_path,
            artifact_dir=args.audit_artifact_dir,
            wave=args.audit_wave,
            lane=args.audit_lane,
            residual_baseline_path=args.residual_baseline_path,
        )
        click.echo("Debt-zero audit artifacts written:")
        for artifact_name, artifact_path in artifact_paths.items():
            click.echo(f"  - {artifact_name}: {artifact_path}")


if __name__ == "__main__":
    main()
