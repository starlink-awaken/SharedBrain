from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
WHITEPAPER = (
    PROJECT_ROOT
    / "docs"
    / "50-reference"
    / "whitepapers"
    / "30-sharedbrain-bos-comprehensive-whitepaper.md"
)
PDF = WHITEPAPER.with_suffix(".pdf")


def test_comprehensive_whitepaper_exists_with_required_sections() -> None:
    assert WHITEPAPER.exists(), f"Missing whitepaper source: {WHITEPAPER}"
    text = WHITEPAPER.read_text(encoding="utf-8")
    required_sections = [
        "# SharedBrain B-OS 综合白皮书",
        "## 一、一页读懂 SharedBrain",
        "## 二、愿景、使命与战略目标",
        "## 三、应用场景、用户旅程与产品价值",
        "## 四、功能架构与能力成熟度",
        "## 五、业务流程与运行闭环",
        "## 六、系统架构",
        "## 七、数据架构",
        "## 八、信息架构",
        "## 九、部署与运行架构",
        "## 十、技术模块地图",
        "## 十一、接口与 API 版图",
        "## 十二、用户、帮助、运维与治理体系",
        "## 十三、案例、FAQ 与规范来源映射",
    ]
    for section in required_sections:
        assert section in text, f"Missing section: {section}"


def test_comprehensive_whitepaper_covers_all_required_viewpoints() -> None:
    assert WHITEPAPER.exists(), f"Missing whitepaper source: {WHITEPAPER}"
    text = WHITEPAPER.read_text(encoding="utf-8")
    required_phrases = [
        "CLI → daemon / control plane → BOS-URI routing → execution / swarm / workers",
        "业务、技术、用户、运维与治理",
        "新用户",
        "开发者",
        "运维人员",
        "治理负责人",
        "应用场景",
        "技术模块地图",
        "接口与 API 版图",
        "部署与运行架构",
        "规范来源映射",
    ]
    for phrase in required_phrases:
        assert phrase in text, f"Missing viewpoint phrase: {phrase}"


def test_comprehensive_whitepaper_pdf_exists_after_export() -> None:
    assert PDF.exists(), f"Missing exported PDF: {PDF}"
    assert PDF.stat().st_size > 0, "Exported PDF is empty"
