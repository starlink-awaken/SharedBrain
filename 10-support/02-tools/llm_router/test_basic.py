"""
简单的功能测试脚本

验证LLM Router的基本功能是否正常工作
"""
import os
import sys

# 添加llm-router包的父目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)  # 02-tools目录
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from llm_router.client import LLMClient  # noqa: E402
from llm_router.config import get_config  # noqa: E402
from llm_router.rate_limiter import get_rate_limiter  # noqa: E402
from llm_router.router import LLMRouter  # noqa: E402


def test_config():
    """测试配置加载"""
    print("测试1: 配置加载...")
    try:
        config = get_config()
        print("  ✅ 配置加载成功")
        print(f"  路由策略: {config.get('router', {}).get('strategy', 'default')}")
        print(f"  Provider数量: {len(config.get('providers', {}))}")
        return True
    except Exception as e:
        print(f"  ❌ 配置加载失败: {e}")
        return False


def test_rate_limiter():
    """测试限流器"""
    print("\n测试2: 限流器...")
    try:
        limiter = get_rate_limiter()
        limiter.get_usage_stats("test_provider")
        print("  ✅ 限流器初始化成功")
        return True
    except Exception as e:
        print(f"  ❌ 限流器初始化失败: {e}")
        return False


def test_provider_creation():
    """测试provider创建"""
    print("\n测试3: Provider创建...")
    try:
        router = LLMRouter()
        providers = router.providers
        print("  ✅ Router创建成功")
        print(f"  已加载 {len(providers)} 个provider:")
        for name in providers.keys():
            print(f"    - {name}")
        return True
    except Exception as e:
        print(f"  ❌ Provider创建失败: {e}")
        return False


def test_get_models():
    """测试获取模型列表"""
    print("\n测试4: 获取模型列表...")
    try:
        client = LLMClient()
        models = client.get_available_models()
        print("  ✅ 模型列表获取成功")
        for provider, model_list in models.items():
            print(f"  {provider}: {len(model_list)} 个模型")
        return True
    except Exception as e:
        print(f"  ❌ 获取模型列表失败: {e}")
        return False


def test_get_stats():
    """测试获取统计信息"""
    print("\n测试5: 获取统计信息...")
    try:
        client = LLMClient()
        stats = client.get_stats()
        print("  ✅ 统计信息获取成功")
        for provider, stat in stats.items():
            print(f"  {provider}: {stat.get('request_count', 0)} 请求")
        return True
    except Exception as e:
        print(f"  ❌ 获取统计信息失败: {e}")
        return False


def test_chat_mock():
    """模拟聊天测试（不实际调用API）"""
    print("\n测试6: Router初始化（不实际调用）...")
    try:
        router = LLMRouter()
        print("  ✅ Router初始化成功")
        print(f"  可用providers: {list(router.providers.keys())}")

        # 检查是否能正确选择provider
        if router.providers:
            first_provider = list(router.providers.values())[0]
            models = first_provider.get_available_models()
            print(f"  第一个provider的模型: {models[:2]}...")
        return True
    except Exception as e:
        print(f"  ❌ Router测试失败: {e}")
        return False


def main():
    """运行所有测试"""
    print("=" * 60)
    print("LLM Router 功能测试")
    print("=" * 60)
    print()

    tests = [
        test_config,
        test_rate_limiter,
        test_provider_creation,
        test_get_models,
        test_get_stats,
        test_chat_mock,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ❌ 测试异常: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"测试完成: {passed} 通过, {failed} 失败")
    print("=" * 60)

    if failed == 0:
        print("\n✅ 所有测试通过！LLM Router已准备就绪。")
        print("\n下一步:")
        print("1. 配置至少一个provider的API Key")
        print("2. 运行示例: python examples/basic_usage.py")
    else:
        print("\n⚠️  部分测试失败，请检查配置。")


if __name__ == "__main__":
    main()
