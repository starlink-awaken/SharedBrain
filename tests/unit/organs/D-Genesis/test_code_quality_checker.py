from __future__ import annotations

"""
---
Type: UnitTest
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'Unit tests for CodeQualityChecker heuristic candidate extraction.'
Tags:
- unit
- d-genesis
- code-quality
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Code Quality Checker ≡ Test
# 内涵 ≝ {Test, Code, Quality, Checker}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestCodeQualityChecker)}
# 功能 ⊢ {Test_Code, Code_Quality, Quality_Init}
# =============================================================================



from organs.D_Genesis.organs.code_quality_checker import CodeQualityChecker


def _build_heuristic_hotspot() -> str:
    long_body = "\n".join(f"    step_{index} = {index}" for index in range(55))
    return (
        "def hotspot(value, items):\n"
        "    total = 0\n"
        "    try:\n"
        "        for item in items:\n"
        "            total += item\n"
        "    except:\n"
        "        return value\n"
        f"{long_body}\n"
        "    return total + value\n"
    )


class TestCodeQualityChecker:
    def test_collect_candidates_reports_heuristic_findings(self) -> None:
        candidates = CodeQualityChecker.collect_candidates(
            _build_heuristic_hotspot(),
            "sample.py",
        )
        rationales = [candidate.rationale.lower() for candidate in candidates]

        assert any("type annotation" in rationale for rationale in rationales)
        assert any("exceeding 50-line threshold" in rationale for rationale in rationales)
        assert any("docstring" in rationale for rationale in rationales)
        assert any("bare 'except:'" in rationale for rationale in rationales)
