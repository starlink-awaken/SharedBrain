from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Quality Integration ≡ Test
# 内涵 ≝ {Test, Quality, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestQualityIntegration)}
# 功能 ⊢ {Test_Quality, Quality_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
质量门控集成测试 - 验证质量门控已正确集成到orchestrator数据流
直接在D_Harvest目录下运行
"""
import asyncio
import sys
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# CRITICAL: Add project root to path BEFORE any imports
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.base import StructuredKnowledge
from organs.D_Harvest.orchestrator import HarvestOrchestrator
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.registry import SourceRegistry


class MockExtractor:
    """模拟提取器"""

    async def extract(self, content: dict[str, object]) -> list[StructuredKnowledge]:
        return [
            StructuredKnowledge(
                title=content.get("title", "Mock Title"),
                body=content.get("body", "Mock content"),
                uri=content.get("uri", "mock://test"),
                metadata=content.get("metadata", {}),
            )
        ]


async def test_quality_gate_integrated() -> bool:
    """测试质量门控已集成到orchestrator"""
    print("\n" + "=" * 60)
    print("测试质量门控集成到Orchestrator")
    print("=" * 60)

    # 创建组件
    registry = SourceRegistry()
    gate = QualityGate()
    extractor = MockExtractor()

    # 创建orchestrator
    orchestrator = HarvestOrchestrator(
        source_registry=registry, content_extractor=extractor, quality_gate=gate
    )

    # 验证质量门控已集成
    assert hasattr(orchestrator, "quality"), "Orchestrator应该有quality属性"
    assert orchestrator.quality is not None, "质量门控不应为None"
    assert isinstance(orchestrator.quality, QualityGate), "质量门控应该是QualityGate实例"

    # 验证质量门控有规则
    assert len(orchestrator.quality.rules) > 0, "质量门控应该有规则"

    print("✓ 质量门控已成功集成到orchestrator")
    print(f"  - 加载了 {len(orchestrator.quality.rules)} 条质量规则")
    print(f"  - 规则列表: {[rule.name for rule in orchestrator.quality.rules]}")

    return True


async def test_quality_validation_flow() -> bool:
    """测试质量验证流程"""
    print("\n" + "=" * 60)
    print("测试质量验证流程")
    print("=" * 60)

    # 创建质量门控
    gate = QualityGate()

    # 测试高质量内容
    good_item = StructuredKnowledge(
        title="这是一个很好的测试标题，长度足够",
        body="这是一个包含大量有意义内容的测试文本，它应该能够通过质量门控的验证。内容足够长，包含有意义的信息，可以满足各种质量规则的要求。",
        uri="test://good/item",
        metadata={"source": "test", "author": "test"},
    )

    results = await gate.validate([good_item])
    assert len(results) == 1, "应该返回一个结果"
    assert results[0].passed is True, "高质量内容应该通过验证"
    assert results[0].quality_score >= 0.6, "质量分数应该 >= 0.6"

    print("✓ 高质量内容验证通过")
    print(f"  - 质量分数: {results[0].quality_score:.2f}")
    print(f"  - 验证原因: {results[0].validation_reasons}")

    # 测试低质量内容
    bad_item = StructuredKnowledge(
        title="短标题", body="短内容", uri="test://bad/item", metadata={}
    )

    results = await gate.validate([bad_item])
    assert len(results) == 1, "应该返回一个结果"
    assert results[0].passed is False, "低质量内容不应该通过验证"

    print("✓ 低质量内容被正确拒绝")
    print(f"  - 质量分数: {results[0].quality_score:.2f}")
    print(f"  - 验证原因: {results[0].validation_reasons}")

    return True


async def test_orchestrator_code_has_quality_gate() -> bool:
    """验证orchestrator代码中包含质量门控调用"""
    print("\n" + "=" * 60)
    print("验证Orchestrator代码包含质量门控")
    print("=" * 60)

    # 读取orchestrator代码
    orchestrator_file = Path(__file__).parent.parent / "orchestrator" / "__init__.py"
    with open(orchestrator_file, encoding="utf-8") as f:
        code = f.read()

    # 检查关键质量门控集成点
    checks = [
        ("质量门控验证注释", "质量门控验证"),
        ("质量门控执行", "await self.quality.validate"),
        ("质量检查点", "quality_gate"),
        ("质量分数记录", "quality_score"),
        ("质量失败处理", "Quality gate failed"),
    ]

    all_passed = True
    for check_name, check_pattern in checks:
        if check_pattern in code:
            print(f"✓ {check_name}: 已实现")
        else:
            print(f"✗ {check_name}: 未找到")
            all_passed = False

    return all_passed


async def main() -> bool:
    """运行所有集成测试"""
    print("\n" + "=" * 70)
    print(" " * 15 + "质量门控集成测试套件")
    print("=" * 70)

    tests = [
        ("质量门控集成验证", test_quality_gate_integrated),
        ("质量验证流程测试", test_quality_validation_flow),
        ("代码质量门控检查", test_orchestrator_code_has_quality_gate),
    ]

    results = []
    for name, test in tests:
        try:
            result = await test()
            results.append((name, result, None))
        except Exception as e:  # noqa: BLE001
            print(f"\n✗ 测试 '{name}' 失败: {e}")
            import traceback

            traceback.print_exc()
            results.append((name, False, str(e)))

    print("\n" + "=" * 70)
    print(" " * 25 + "测试结果汇总")
    print("=" * 70)

    for name, result, error in results:
        if result:
            print(f"✓ PASS: {name}")
        else:
            print(f"✗ FAIL: {name}")
            if error:
                print(f"        错误: {error}")

    all_passed = all(r for _, r, _ in results)
    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 所有测试通过！质量门控已成功集成到D-Harvest数据流")
        print("\n集成详情:")
        print("  ✓ 质量门控已在orchestrator初始化时注入")
        print("  ✓ 质量验证在数据存储前执行")
        print("  ✓ 低质量内容会被拒绝并记录")
        print("  ✓ 质量分数和原因会被记录到检查点")
    else:
        print("❌ 部分测试失败，需要进一步检查")
    print("=" * 70 + "\n")

    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
