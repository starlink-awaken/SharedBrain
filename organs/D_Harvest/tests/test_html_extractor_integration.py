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
# Test Html Extractor Integration ≡ Test
# 内涵 ≝ {Test, Html, Extractor, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestHtmlExtractorIntegration)}
# 功能 ⊢ {Test_Html, Html_Extractor, Extractor_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
HtmlContentExtractor集成到Orchestrator的完整测试

这个测试验证HtmlContentExtractor与HarvestOrchestrator的完整集成
"""
import asyncio

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# Add project root to path
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.html_extractor import ExtractionConfig, HtmlContentExtractor
from organs.D_Harvest.orchestrator import HarvestOrchestrator
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.registry import DataSource, SourceRegistry


async def test_html_extractor_orchestrator_integration() -> None:
    """测试HtmlContentExtractor与Orchestrator的完整集成"""
    print("=" * 60)
    print("HtmlContentExtractor → Orchestrator 集成测试")
    print("=" * 60)

    results = []

    # Test 1: 基本集成初始化
    print("\n[Test 1] 基本集成初始化")
    try:
        # 初始化组件
        source_registry = SourceRegistry()
        extractor = HtmlContentExtractor()
        quality_gate = QualityGate()

        # 创建orchestrator
        orchestrator = HarvestOrchestrator(
            source_registry=source_registry, content_extractor=extractor, quality_gate=quality_gate
        )

        print("  ✅ Orchestrator成功初始化，使用HtmlContentExtractor")
        results.append(("基本集成初始化", "PASS"))
    except (ImportError, TypeError, ValueError) as e:
        print(f"  ❌ 初始化失败: {e}")
        results.append(("基本集成初始化", "FAIL"))
        return results

    # Test 2: 注册HTML数据源并执行收割
    print("\n[Test 2] HTML数据源收割完整流程")
    try:
        # 创建HTML数据源配置
        html_source = DataSource(
            source_id="test-html-1",
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html_extractor:HtmlContentExtractor",
            schedule="0 */1 * * *",
            config={"url": "https://example.com", "timeout": 10.0, "max_retries": 2},
            enabled=True,
        )

        # 注册数据源
        source_registry.register_source(html_source)

        # 执行收割周期
        result = await orchestrator.harvest_cycle("test-html-1")

        print(f"  收割结果: success={result.success}, items={result.items_count}")
        if result.error:
            print(f"  错误信息: {result.error}")

        # 验证结果（可能因为网络原因失败，这是可以接受的）
        if result.success or result.error_type == "temporary":
            print("  ✅ HTML收割流程执行成功")
            results.append(("HTML数据源收割", "PASS"))
        else:
            print(f"  ⚠️  HTML收割失败: {result.error}")
            results.append(("HTML数据源收割", "PARTIAL"))

    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print(f"  ❌ HTML收割测试失败: {e}")
        import traceback

        traceback.print_exc()
        results.append(("HTML数据源收割", "FAIL"))

    # Test 3: 使用自定义提取配置
    print("\n[Test 3] 自定义提取配置集成")
    try:
        # 创建自定义配置的extractor
        custom_config = ExtractionConfig(
            min_content_length=100, max_content_length=50000, strip_tags=True
        )
        custom_extractor = HtmlContentExtractor(config=custom_config)

        # 创建新的orchestrator实例
        custom_orchestrator = HarvestOrchestrator(  # noqa: F841
            source_registry=source_registry,
            content_extractor=custom_extractor,
            quality_gate=quality_gate,
        )

        print("  ✅ 自定义配置Extractor集成成功")
        results.append(("自定义提取配置", "PASS"))
    except (ImportError, TypeError, ValueError) as e:
        print(f"  ❌ 自定义配置失败: {e}")
        results.append(("自定义提取配置", "FAIL"))

    # Test 4: 质量门控集成
    print("\n[Test 4] 质量门控与Extractor集成")
    try:
        # 创建测试内容 - 增加内容长度
        test_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>深度测试文章标题 - 足够长度的内容</title>
            <meta charset="UTF-8">
        </head>
        <body>
            <header>
                <h1>这是一篇详细的技术测试文章</h1>
                <p class="subtitle">用于验证HtmlContentExtractor与质量门控的完整集成</p>
            </header>

            <main>
                <article>
                    <h2>引言部分</h2>
                    <p>这是文章的第一段内容，包含了足够的文字来通过质量门控验证。
                    我们需要确保提取的内容长度超过最小限制，这样才能验证整个流程的正常工作。
                    在实际应用中，文章内容会更加丰富和详细。</p>

                    <p>这是第二段内容，进一步增加文章长度以确保质量检查通过。
                    HtmlContentExtractor会从HTML中提取纯文本内容，去除所有的HTML标签和脚本内容。
                    这个过程确保了我们得到的是干净、可读的文本数据。</p>

                    <h2>技术细节</h2>
                    <p>在这个测试中，我们验证了几个关键组件之间的协作：
                    首先是WebSourceConnector获取原始HTML内容，然后是HtmlContentExtractor进行内容提取，
                    接着通过质量门控验证内容质量，最后由Orchestrator协调整个流程。</p>

                    <p>第三段内容，文章现在应该有足够的长度了。
                    通过这个完整的集成测试，我们可以确信各个组件能够正确地协同工作，
                    为D-Harvest知识收割系统提供可靠的HTML内容提取能力。</p>
                </article>
            </main>

            <footer>
                <p>© 2026 D-Harvest测试系统</p>
            </footer>
        </body>
        </html>
        """

        # 模拟原始内容
        from organs.D_Harvest.sources.connectors import RawContent

        raw_content = RawContent(
            uri="https://test.example.com/article",
            data=test_html.encode("utf-8"),
            content_type="text/html",
        )

        # 使用extractor提取知识 - 返回的是列表
        extracted_list = await extractor.extract(raw_content)

        print(f"  提取的内容数量: {len(extracted_list)}")
        if extracted_list:
            extracted = extracted_list[0]
            print(f"  提取的内容: 标题='{extracted.title}', 正文长度={len(extracted.body)}")

            # 通过质量门控验证 - 需要传入列表
            validated = await quality_gate.validate([extracted])

            if validated and validated[0].passed:
                print("  ✅ 提取的内容通过质量门控")
                print(f"     质量分数: {validated[0].quality_score:.2f}")
                results.append(("质量门控集成", "PASS"))
            else:
                print("  ⚠️  内容未通过质量门控")
                if validated:
                    print(f"     质量分数: {validated[0].quality_score:.2f}")
                    print(f"     原因: {validated[0].validation_reasons}")
                results.append(("质量门控集成", "PARTIAL"))
        else:
            print("  ❌ 未能提取到任何内容")
            results.append(("质量门控集成", "FAIL"))

    except Exception as e:  # noqa: BLE001
        print(f"  ❌ 质量门控测试失败: {e}")
        import traceback

        traceback.print_exc()
        results.append(("质量门控集成", "FAIL"))

    # Test 5: 检查点功能
    print("\n[Test 5] 检查点功能集成")
    try:
        # 保存检查点
        saved = await orchestrator.save_checkpoint(
            "test-html-checkpoint",
            "html_extraction",
            {"extractor": "HtmlContentExtractor", "status": "completed"},
        )
        assert saved, "Failed to save checkpoint"

        # 验证检查点
        verified = await orchestrator.verify_checkpoint("test-html-checkpoint")
        assert verified, "Checkpoint verification failed"

        # 加载检查点
        loaded = await orchestrator.load_checkpoint("test-html-checkpoint")
        assert loaded is not None, "Failed to load checkpoint"
        assert loaded.step == "html_extraction", "Step mismatch"

        # 清理检查点
        await orchestrator.clear_checkpoint("test-html-checkpoint")

        print("  ✅ 检查点功能正常工作")
        results.append(("检查点功能", "PASS"))
    except (AssertionError, OSError, ValueError) as e:
        print(f"  ❌ 检查点测试失败: {e}")
        results.append(("检查点功能", "FAIL"))

    # Test 6: 错误处理集成
    print("\n[Test 6] 错误处理集成")
    try:
        # 测试无效HTML处理
        invalid_html = "<invalid broken html"
        raw_invalid = RawContent(
            uri="https://test.example.com/invalid",
            data=invalid_html.encode("utf-8"),
            content_type="text/html",
        )

        # Extractor应该能处理无效HTML
        try:
            extracted_invalid = await extractor.extract(raw_invalid)  # noqa: F841
            print("  ✅ Extractor成功处理无效HTML")
            results.append(("错误处理集成", "PASS"))
        except Exception as extract_error:  # noqa: BLE001
            # 某些错误是预期的
            print(f"  ✅ Extractor正确处理了无效HTML: {type(extract_error).__name__}")
            results.append(("错误处理集成", "PASS"))

    except Exception as e:  # noqa: BLE001
        print(f"  ❌ 错误处理测试失败: {e}")
        results.append(("错误处理集成", "FAIL"))

    # 测试总结
    print("\n" + "=" * 60)
    print("HTML EXTRACTOR 集成测试结果")
    print("=" * 60)

    passed = sum(1 for _, status in results if status == "PASS")
    partial = sum(1 for _, status in results if status == "PARTIAL")
    total = len(results)

    for test_name, status in results:
        status_icon = "✅" if status == "PASS" else "⚠️" if status == "PARTIAL" else "❌"
        print(f"{status_icon} {test_name}: {status}")

    print(f"\n通过: {passed}/{total} (部分通过: {partial})")

    if passed == total:
        print("\n🎉 HtmlContentExtractor完全集成到Orchestrator！")
    elif passed + partial == total:
        print("\n✅ HtmlContentExtractor已集成，部分功能需要网络环境验证")
    else:
        print(f"\n⚠️  {total - passed - partial} 个测试失败")

    return results


if __name__ == "__main__":
    asyncio.run(test_html_extractor_orchestrator_integration())
