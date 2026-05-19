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
# Concurrent Harvest Example ≡ Module
# 内涵 ≝ {Concurrent, Harvest, Example}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ConcurrentHarvestExample)}
# 功能 ⊢ {Concurrent_Harvest, Harvest_Example, Example_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: example
# status: active
# ---
"""
并行收割示例

演示如何使用 HarvestOrchestrator 的并行收割功能
"""

import asyncio
from pathlib import Path

from organs.D_Harvest.extractors.base import IContentExtractor
from organs.D_Harvest.orchestrator import HarvestOrchestrator, HarvestResult
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.registry import DataSource, SourceRegistry


async def main() -> None:
    """并行收割示例"""

    # 1. 初始化组件
    registry = SourceRegistry(config_path="organs/D_Harvest/sources/config/")

    # 添加示例数据源
    for i in range(5):
        registry.register_source(
            DataSource(
                source_id=f"example-source-{i}",
                type="web",
                connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
                extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
                schedule="0 */1 * * *",
                enabled=True,
                config={"url": f"https://example{i}.com"},
            )
        )

    # 2. 初始化编排器
    orchestrator = HarvestOrchestrator(
        source_registry=registry,
        content_extractor=IContentExtractor(),
        quality_gate=QualityGate(min_quality_score=0.6),
        checkpoint_dir=Path(".omc/checkpoints/harvest"),
    )

    # 3. 定义进度回调
    def on_progress(
        completed: int, total: int, source_id: str, result: HarvestResult
    ) -> None:
        status = "✅" if result.success else "❌"
        print(
            f"{status} [{completed}/{total}] {source_id}: "
            f"items={result.items_count}, error={result.error}"
        )

    # 4. 执行并行收割
    print("=" * 60)
    print("并行收割示例")
    print("=" * 60)

    results = await orchestrator.harvest_multiple(
        source_ids=["example-source-0", "example-source-1", "example-source-2"],
        max_concurrent=3,  # 最多3个并发
        per_source_timeout=30.0,  # 每个源30秒超时
        batch_timeout=120.0,  # 整体120秒超时
        progress_callback=on_progress,
    )

    # 5. 获取统计信息
    stats = orchestrator.get_harvest_statistics(results)

    print("\n" + "=" * 60)
    print("收割统计")
    print("=" * 60)
    print(f"总数据源: {stats['total_sources']}")
    print(f"成功: {stats['succeeded']}")
    print(f"失败: {stats['failed']}")
    print(f"成功率: {stats['success_rate']:.1%}")
    print(f"总收割项: {stats['total_items_harvested']}")

    if stats["error_breakdown"]:
        print("\n错误分布:")
        for error_type, count in stats["error_breakdown"].items():
            print(f"  - {error_type}: {count}")

    # 6. 收割所有启用的源
    print("\n" + "=" * 60)
    print("收割所有启用的数据源")
    print("=" * 60)

    all_results = await orchestrator.harvest_all_enabled(max_concurrent=5, per_source_timeout=30.0)

    print(f"总共收割了 {len(all_results)} 个数据源")


if __name__ == "__main__":
    asyncio.run(main())
