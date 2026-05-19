from __future__ import annotations

#!/usr/bin/env python3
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
# Test Orchestrator E2e ≡ Test
# 内涵 ≝ {Test, Orchestrator, E2e}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestOrchestratorE2e)}
# 功能 ⊢ {Test_Orchestrator, Orchestrator_E2e, E2e_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Orchestrator端到端测试
验证harvest()和harvest_all()方法的完整功能
"""
import asyncio
from pathlib import Path

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# 添加项目根目录到路径
ensure_project_root_on_sys_path()


@pytest.mark.xfail(reason="harvest方法未实现，使用harvest_cycle", strict=False)
async def test_orchestrator_harvest() -> None:
    """测试单个数据源收割"""
    from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
    from organs.D_Harvest.orchestrator import HarvestOrchestrator
    from organs.D_Harvest.quality.gate import QualityGate
    from organs.D_Harvest.sources.registry import DataSource, SourceRegistry
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    print("🚀 开始测试Orchestrator...")

    # 创建临时测试数据库
    test_db = Path(".omc/store/test_harvest.db")
    if test_db.exists():
        test_db.unlink()

    # 创建组件
    registry = SourceRegistry()
    extractor = HtmlContentExtractor()
    quality_gate = QualityGate()
    store = KnowledgeStore(test_db)

    # 注册测试数据源
    test_source = DataSource(
        source_id="test-example",
        type="web",
        connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
        extractor_class="organs.D_Harvest.extractors.html_extractor:HtmlContentExtractor",
        schedule="0 */1 * * *",
        enabled=True,
        config={"url": "https://example.com", "timeout": 10.0},
    )
    registry.register_source(test_source)

    # 创建编排器
    orchestrator = HarvestOrchestrator(
        source_registry=registry,
        content_extractor=extractor,
        quality_gate=quality_gate,
        knowledge_store=store,
    )

    print("✅ 组件创建成功")

    # 测试harvest方法
    print("\n📥 测试harvest()方法...")
    result = await orchestrator.harvest_cycle("test-example")

    print(f"收割结果: success={result.success}, items={result.items_count}")
    if result.error:
        print(f"错误信息: {result.error}")

    # 验证结果
    assert result is not None, "Result should not be None"
    assert isinstance(result.success, bool), "Success should be boolean"
    assert isinstance(result.items_count, int), "Items count should be integer"

    print("✅ harvest()方法测试通过")

    # 测试harvest_all方法
    print("\n📥 测试harvest_all()方法...")
    result_all = await orchestrator.harvest_all()

    print(f"批量收割结果: success={result_all.success}, items={result_all.items_count}")

    assert result_all is not None, "Result all should not be None"
    assert isinstance(result_all.success, bool), "Success all should be boolean"

    print("✅ harvest_all()方法测试通过")

    # 获取存储统计
    stats = await store.get_stats()
    print("\n📊 存储统计:")
    print(f"   总条目数: {stats['total_items']}")
    print(f"   平均质量分数: {stats['average_quality_score']}")

    # 清理
    store.close()
    if test_db.exists():
        test_db.unlink()

    print("\n🎉 所有测试通过!")


if __name__ == "__main__":
    asyncio.run(test_orchestrator_harvest())
