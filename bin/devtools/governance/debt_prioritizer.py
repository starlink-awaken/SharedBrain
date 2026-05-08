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

from __future__ import annotations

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
        status_upper = raw_status.upper()
        if "RESOLVED" in status_upper or "✅" in raw_status:
            return DebtStatus.RESOLVED.value
        if "PARTIAL" in status_upper:
            return DebtStatus.PARTIAL.value
        if "IN_PROGRESS" in status_upper:
            return DebtStatus.IN_PROGRESS.value
        if "OPEN" in status_upper:
            return DebtStatus.OPEN.value
        if "WONT_FIX" in status_upper:
            return DebtStatus.WONT_FIX.value
        return None

    def _load_from_ssot_table(self, content: str) -> tuple[SsotParseState, int]:
        table_row_pattern = re.compile(
            r"^\|\s*(TD-\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(P\d)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$"
        )

        loaded = 0
        in_active_section = False
        saw_active_section = False
        saw_table_header = False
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
                continue

            if stripped.startswith("| ID "):
                saw_table_header = True
                continue

            match = table_row_pattern.match(stripped)
            if stripped.startswith("|"):
                saw_data_row = True
            if match is None:
                if stripped.startswith("|"):
                    self._debts = []
                    return SsotParseState.INVALID, 0
                continue

            debt_id, title, source, priority, impact, status_raw = match.groups()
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

    args = parser.parse_args()

    prioritizer = DebtPrioritizer()

    # 加载债务登记册
    prioritizer.load_from_markdown(args.register_path)

    if args.format == "json":
        report = prioritizer.generate_report("json")
    else:
        report = prioritizer.generate_report("text")

    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        click.echo(f"Report written to {args.output}")
    else:
        click.echo(report)


if __name__ == "__main__":
    main()
