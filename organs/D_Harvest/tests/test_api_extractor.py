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
# Test Api Extractor ≡ Test
# 内涵 ≝ {Test, Api, Extractor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestApiExtractor)}
# 功能 ⊢ {Test_Api, Api_Extractor, Extractor_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
API JSON Extractor测试 - 验证JSONPath表达式和各种JSON结构
"""
import asyncio
import json
import sys

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# Add project root to path
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.api_extractor import (
    ApiContentExtractor,
    ApiExtractionConfig,
    JsonPathExtractor,
)
from organs.D_Harvest.sources.connectors import RawContent


async def test_jsonpath_basic() -> bool:
    """测试基础JSONPath表达式"""
    print("\n[Test 1] 基础JSONPath表达式")
    try:
        data = {
            "title": "测试标题",
            "content": "测试内容，足够长来通过验证。这里还有更多内容确保长度满足要求。",
            "author": "老王",
        }

        # 测试基础路径提取
        extractor = JsonPathExtractor("$.title")
        result = extractor.extract(data)
        assert result == "测试标题", f"Expected '测试标题', got '{result}'"

        extractor2 = JsonPathExtractor("$.content")
        result2 = extractor2.extract(data)
        assert "测试内容" in result2, f"Expected content with '测试内容', got '{result2}'"

        print("  ✅ 基础JSONPath表达式工作正常")
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_jsonpath_nested() -> bool:
    """测试嵌套JSONPath表达式"""
    print("\n[Test 2] 嵌套JSONPath表达式")
    try:
        data = {
            "data": {
                "user": {"name": "老王", "id": 123},
                "post": {
                    "title": "嵌套标题",
                    "body": "嵌套内容，足够长的正文内容来满足验证要求。继续增加内容。",
                },
            }
        }

        # 测试嵌套路径
        extractor = JsonPathExtractor("$.data.user.name")
        result = extractor.extract(data)
        assert result == "老王", f"Expected '老王', got '{result}'"

        extractor2 = JsonPathExtractor("$.data.post.title")
        result2 = extractor2.extract(data)
        assert result2 == "嵌套标题", f"Expected '嵌套标题', got '{result2}'"

        print("  ✅ 嵌套JSONPath表达式工作正常")
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_api_extractor_basic() -> bool:
    """测试基础API提取"""
    print("\n[Test 3] 基础API提取")
    try:
        config = ApiExtractionConfig(title_path="$.title", body_path="$.content")
        extractor = ApiContentExtractor(config)

        json_data = {
            "title": "API测试文章",
            "content": "这是一篇通过API获取的测试文章。内容足够长来通过质量验证。还有更多内容确保满足要求。",
        }

        raw = RawContent(
            uri="https://api.example.com/article/1",
            data=json.dumps(json_data).encode("utf-8"),
            content_type="application/json",
        )

        result = await extractor.extract(raw)

        assert len(result) == 1, f"Expected 1 result, got {len(result)}"
        assert result[0].title == "API测试文章", f"Title mismatch: {result[0].title}"
        assert "API获取" in result[0].body, f"Body content incorrect: {result[0].body}"

        print("  ✅ 基础API提取工作正常")
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_api_extractor_complex() -> bool:
    """测试复杂API提取 - 嵌套字段和元数据"""
    print("\n[Test 4] 复杂API提取（嵌套+元数据）")
    try:
        config = ApiExtractionConfig(
            title_path="$.data.post.title",
            body_path="$.data.post.body",
            metadata_paths={"author": "$.data.user.name", "user_id": "$.data.user.id"},
        )
        extractor = ApiContentExtractor(config)

        json_data = {
            "data": {
                "user": {"name": "老王", "id": 999},
                "post": {
                    "title": "复杂API测试",
                    "body": "这是复杂API的测试内容，包含了嵌套的数据结构。内容足够长来通过验证。继续增加更多内容。",
                },
            }
        }

        raw = RawContent(
            uri="https://api.example.com/complex",
            data=json.dumps(json_data).encode("utf-8"),
            content_type="application/json",
        )

        result = await extractor.extract(raw)

        assert len(result) == 1, f"Expected 1 result, got {len(result)}"
        assert result[0].title == "复杂API测试", f"Title mismatch: {result[0].title}"
        assert result[0].metadata.get("author") == "老王", "Author mismatch"
        assert result[0].metadata.get("user_id") == 999, "User ID mismatch"

        print("  ✅ 复杂API提取工作正常")
        print(
            f"     提取的元数据: author={result[0].metadata.get('author')}, user_id={result[0].metadata.get('user_id')}"
        )
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_api_extractor_array() -> bool:
    """测试数组提取"""
    print("\n[Test 5] 数组提取")
    try:
        config = ApiExtractionConfig(
            title_path="$.title",
            body_path="$.description",
            array_mode=True,
            array_item_path="$.data.items[*]",
        )
        extractor = ApiContentExtractor(config)

        json_data = {
            "data": {
                "items": [
                    {
                        "title": "数组项目1",
                        "description": "第一个数组项目的内容，足够长来通过验证。还有更多内容。",
                    },
                    {
                        "title": "数组项目2",
                        "description": "第二个数组项目的内容，同样足够长来通过验证要求。继续增加内容。",
                    },
                    {
                        "title": "数组项目3",
                        "description": "第三个数组项目的内容，也是足够长的内容来满足验证。更多内容。",
                    },
                ]
            }
        }

        raw = RawContent(
            uri="https://api.example.com/items",
            data=json.dumps(json_data).encode("utf-8"),
            content_type="application/json",
        )

        result = await extractor.extract(raw)

        assert len(result) == 3, f"Expected 3 results, got {len(result)}"
        assert result[0].title == "数组项目1", "First title mismatch"
        assert result[1].title == "数组项目2", "Second title mismatch"
        assert result[2].title == "数组项目3", "Third title mismatch"

        print("  ✅ 数组提取工作正常")
        print(f"     提取了 {len(result)} 个数组项目")
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_required_fields_validation() -> bool:
    """测试必需字段验证"""
    print("\n[Test 6] 必需字段验证")
    try:
        config = ApiExtractionConfig(
            title_path="$.title",
            body_path="$.content",
            required_fields=["$.title", "$.content", "$.author"],
        )
        extractor = ApiContentExtractor(config)

        # 缺少必需字段author的数据
        json_data = {
            "title": "缺少字段测试",
            "content": "这篇文章缺少必需的author字段，但内容足够长来通过长度验证。还有更多内容。",
        }

        raw = RawContent(
            uri="https://api.example.com/incomplete",
            data=json.dumps(json_data).encode("utf-8"),
            content_type="application/json",
        )

        result = await extractor.extract(raw)

        # 应该返回空列表，因为缺少必需字段
        assert len(result) == 0, f"Expected 0 results (missing required field), got {len(result)}"

        print("  ✅ 必需字段验证工作正常")
        print("     正确拒绝了缺少必需字段的数据")
        return True
    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_error_handling() -> bool:
    """测试错误处理"""
    print("\n[Test 7] 错误处理")
    try:
        extractor = ApiContentExtractor()

        # 无效的JSON数据
        invalid_json = "这不是有效的JSON数据"
        raw = RawContent(
            uri="https://api.example.com/invalid",
            data=invalid_json.encode("utf-8"),
            content_type="application/json",
        )

        try:
            _result = await extractor.extract(raw)
            print("  ❌ 应该抛出异常但没有")
            return False
        except ValueError as e:
            print(f"  ✅ 正确处理了无效JSON: {str(e)[:50]}...")
            return True

    except (AssertionError, KeyError, TypeError, ValueError) as e:
        print(f"  ❌ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


async def run_all_tests() -> bool:
    """运行所有测试"""
    print("=" * 60)
    print("API JSON Extractor 测试套件")
    print("=" * 60)

    tests = [
        test_jsonpath_basic,
        test_jsonpath_nested,
        test_api_extractor_basic,
        test_api_extractor_complex,
        test_api_extractor_array,
        test_required_fields_validation,
        test_error_handling,
    ]

    results = []
    for test in tests:
        try:
            result = await test()
            results.append((test.__name__, result))
        except Exception as e:  # noqa: BLE001
            print(f"❌ 测试 {test.__name__} 异常: {e}")
            results.append((test.__name__, False))

    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")

    print(f"\n总计: {passed}/{total} 测试通过")

    if passed == total:
        print("\n🎉 所有测试通过！API JSON Extractor功能完善！")
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")

    return passed == total


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
