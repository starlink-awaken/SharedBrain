"""
高级使用示例

演示LLM Router的高级功能
"""
import os
import sys

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llm_router import LLMClient, LLMRouter
from llm_router.providers.base import ProviderError, RateLimitError


def example_custom_config():
    """示例1: 使用自定义配置"""
    print("=" * 60)
    print("示例1: 使用自定义配置")
    print("=" * 60)

    # 指定配置文件路径
    # config_path = "/path/to/custom_config.yaml"
    # client = LLMClient(config_path=config_path)

    # 或者直接创建router并传入配置
    # config = {
    #     "providers": {
    #         "cerebras": {
    #             "api_key": "your_key_here",
    #             "daily_limit": 100,
    #             "enabled": True,
    #         },
    #         "groq": {
    #             "api_key": "your_key_here",
    #             "daily_limit": 50,
    #             "enabled": True,
    #         },
    #     },
    #     "router": {
    #         "strategy": "performance",  # cost/performance/availability/random
    #     },
    # }
    # client = LLMClient(router=LLMRouter())

    print("自定义配置示例（请根据实际情况取消注释代码）")
    print()


def example_error_handling():
    """示例2: 错误处理"""
    print("=" * 60)
    print("示例2: 错误处理")
    print("=" * 60)

    client = LLMClient()

    try:
        response = client.chat("测试请求")
        print(f"响应: {response}")

    except RateLimitError as e:
        print(f"限流错误: {e}")
        print("建议: 等待一段时间再试，或切换到其他provider")

    except ProviderError as e:
        print(f"Provider错误: {e}")
        print("建议: 检查API Key配置，或尝试其他provider")

    except Exception as e:
        print(f"未知错误: {e}")
    print()


def example_model_selection():
    """示例3: 手动选择模型"""
    print("=" * 60)
    print("示例3: 手动选择模型")
    print("=" * 60)

    client = LLMClient()

    # 使用特定模型
    models = client.get_available_models()

    # 示例：使用Groq的Llama 3.3 70B
    if "groq" in models:
        response = client.chat(
            "你好，请介绍一下Llama 3.3",
            model="llama-3.3-70b-versatile",
        )
        print(f"响应 (Groq Llama 3.3 70B): {response[:100]}...")
    print()


def example_streaming_like():
    """示例4: 模拟流式输出（虽然当前不支持真正的流式）"""
    print("=" * 60)
    print("示例4: 模拟流式输出")
    print("=" * 60)

    client = LLMClient()

    # 当前版本不支持真正的流式输出
    # 但可以通过分段获取来模拟
    prompt = "请写一段简短的诗，不超过100字"

    response = client.chat(prompt)

    print("响应:")
    print(response)
    print()

    # 注意：真正的流式输出需要provider支持，当前版本暂不支持
    # 未来版本会添加stream参数
    print("(注：当前版本不支持真正的流式输出，未来版本会支持)")
    print()


def example_comparison():
    """示例5: 对比不同provider"""
    print("=" * 60)
    print("示例5: 对比不同provider")
    print("=" * 60)

    client = LLMClient()
    prompt = "用一句话解释什么是机器学习"

    providers_to_compare = []
    models = client.get_available_models()

    for provider in models.keys():
        if provider in ["cerebras", "groq"]:  # 只对比几个主要的
            providers_to_compare.append(provider)

    print(f"对比问题: {prompt}\n")

    for provider_name in providers_to_compare:
        try:
            provider_client = client.with_provider(provider_name)
            result = provider_client.chat_with_details(prompt)

            print(f"{provider_name}:")
            print(f"  响应: {result['content']}")
            print(f"  延迟: {result['latency']:.2f}秒")
            print(f"  Tokens: {result['tokens_used']}")
            print()

        except Exception as e:
            print(f"{provider_name}: 失败 - {e}")
            print()


def example_strategy_comparison():
    """示例6: 对比不同路由策略"""
    print("=" * 60)
    print("示例6: 对比不同路由策略")
    print("=" * 60)

    prompt = "计算 fibonacci(30)"

    strategies = ["cost", "performance", "availability", "random"]

    for strategy in strategies:
        try:
            client = LLMClient()
            strategy_client = client.with_strategy(strategy)
            result = strategy_client.chat_with_details(prompt)

            print(f"{strategy}:")
            print(f"  Provider: {result['provider']}")
            print(f"  延迟: {result['latency']:.2f}秒")
            print()

        except Exception as e:
            print(f"{strategy}: 失败 - {e}")
            print()


def example_batch_requests():
    """示例7: 批量请求"""
    print("=" * 60)
    print("示例7: 批量请求")
    print("=" * 60)

    client = LLMClient()

    prompts = [
        "什么是Python？",
        "什么是JavaScript？",
        "什么是Go语言？",
    ]

    print("发送批量请求...")
    print()

    for i, prompt in enumerate(prompts, 1):
        try:
            result = client.chat_with_details(prompt)
            print(f"请求 {i}:")
            print(f"  问题: {prompt}")
            print(f"  Provider: {result['provider']}")
            print(f"  响应: {result['content'][:80]}...")
            print()

        except Exception as e:
            print(f"请求 {i} 失败: {e}")
            print()


def example_conversation_state():
    """示例8: 维护对话状态"""
    print("=" * 60)
    print("示例8: 维护对话状态")
    print("=" * 60)

    client = LLMClient()

    # 初始化对话
    messages = [
        {"role": "system", "content": "你是一个友好的AI助手"},
    ]

    # 多轮对话
    user_inputs = [
        "我的名字是Alice",
        "你还记得我的名字吗？",
        "我的名字是什么？",
    ]

    for user_input in user_inputs:
        # 添加用户消息
        messages.append({"role": "user", "content": user_input})

        # 发送请求
        response = client.chat_history(messages)

        print(f"用户: {user_input}")
        print(f"助手: {response}")
        print()

        # 添加助手响应到历史
        messages.append({"role": "assistant", "content": response})

    print()


def example_with_router():
    """示例9: 直接使用LLMRouter"""
    print("=" * 60)
    print("示例9: 直接使用LLMRouter")
    print("=" * 60)

    # 创建router
    router = LLMRouter()

    # 使用router的chat方法
    response = router.chat("你好", model="llama-3.3-70b")

    print(f"响应: {response['content']}")
    print(f"Provider: {response['provider']}")
    print(f"Model: {response['model']}")
    print()

    # 或者使用chat_completion
    messages = [
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好！"},
        {"role": "user", "content": "介绍一下自己"},
    ]
    response = router.chat_completion(messages)

    print(f"多轮对话响应: {response['content']}")
    print()


if __name__ == "__main__":
    # 运行所有示例
    examples = [
        example_custom_config,
        example_error_handling,
        example_model_selection,
        example_streaming_like,
        example_comparison,
        example_strategy_comparison,
        example_batch_requests,
        example_conversation_state,
        example_with_router,
    ]

    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"示例运行失败: {e}")
            import traceback
            traceback.print_exc()
            print()

    print("=" * 60)
    print("所有示例运行完成")
    print("=" * 60)
