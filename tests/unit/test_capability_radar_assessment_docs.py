from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT = PROJECT_ROOT / "docs" / "reports" / "2026-05-17-capability-radar-assessment.md"
DATA = PROJECT_ROOT / "docs" / "reports" / "2026-05-17-capability-radar-assessment.json"
ASSET_DIR = PROJECT_ROOT / "docs" / "reports" / "assets"
SVGS = [
    ASSET_DIR / "2026-05-17-overall-radar.svg",
    ASSET_DIR / "2026-05-17-scenarios-radar.svg",
    ASSET_DIR / "2026-05-17-functions-radar.svg",
]


def test_capability_radar_report_exists_with_required_sections() -> None:
    assert REPORT.exists(), f"Missing radar report: {REPORT}"
    text = REPORT.read_text(encoding="utf-8")

    required_sections = [
        "# SharedBrain B-OS 场景与功能多维评分雷达评估",
        "## 1. 评分模型",
        "## 2. 项目总体雷达",
        "## 3. 场景雷达",
        "## 4. 功能雷达",
        "## 5. 关键结论",
        "## 6. 相比 2026-05-16 基线的变化",
        "## 7. 评分数据引用",
    ]
    for section in required_sections:
        assert section in text, f"Missing section: {section}"


def test_capability_radar_data_file_has_expected_shape() -> None:
    assert DATA.exists(), f"Missing radar data: {DATA}"
    payload = json.loads(DATA.read_text(encoding="utf-8"))

    assert payload["dimensions"] == [
        "产品价值",
        "成熟度",
        "可用性",
        "可运维性",
        "治理可控性",
        "生态扩展性",
    ]
    assert set(payload["overall"].keys()) == {"label", "scores", "average"}
    assert len(payload["overall"]["scores"]) == 6
    assert len(payload["scenarios"]) == 8
    assert len(payload["functions"]) == 8
    assert len(payload["evidence_sources"]) >= 8


def test_capability_radar_svg_assets_exist_and_are_nonempty() -> None:
    for svg in SVGS:
        assert svg.exists(), f"Missing radar svg asset: {svg}"
        assert svg.stat().st_size > 0, f"Empty radar svg asset: {svg}"
