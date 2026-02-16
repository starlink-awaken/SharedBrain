"""
基础使用示例

演示LLM Router的最简使用方式
"""
import sys
import os

# 添加父目录到路径，以便导入llm_router
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llm_router import LLMClient, LLMRouter


def example_simple_chat():
    """示例1: 最简单的单轮聊天"""
    print("=" * 60)
    print("示例1: 最简单的单轮聊天")
    print("=" * 60)

    # 创建客户端（自动从环境变量或默认配置加载）
    client = LLMClient()

    # 发起单轮聊天
    response = client.chat("你好，请用一句话介绍一下自己")

    print(f"响应: {response}")
    print()


def example_multi_turn_chat():
    """示例2: 多轮对话"""
    print("=" * 60)
    print("示例2: 多轮对话")
    print("=" * 60)

    client = LLMClient()

    messages = [
        {"role": "user", "content": "我想学习Python"},
        {"role": "assistant", "content": "很好！Python是一门优秀的编程语言。你想从哪里开始学起？"},
        {"role": "user", "content": "请给我推荐一些学习资源"},
    ]

    response = client.chat_history(messages)
    print(f"响应: {response}")
    print()


def example_with_details():
    """示例3: 获取详细响应信息"""
    print("=" * 60)
    print("示例3: 获取详细响应信息")
    print("=" * 60)

    client = LLMClient()

    # 获取完整响应信息（包括provider、tokens、latency等）
    result = client.chat_with_details("解释什么是量子计算")

    print(f"内容: {result['content']}")
    print(f"模型: {result['model']}")
    print(f"提供商: {result['provider']}")
    print(f"使用的tokens: {result['tokens_used']}")
    print(f"延迟: {result['latency']:.2f}秒")
    print()


def example_specify_provider():
    """示例4: 指定provider"""
    print("=" * 60)
    print("示例4: 指定provider")
    print("=" * 60)

    client = LLMClient()

    # 创建使用指定provider的客户端
    groq_client = client.with_provider("groq")

    response = groq_client.chat("你好，请介绍一下Groq")
    print(f"响应 (Groq): {response}")
    print()


def example_specify_strategy():
    """示例5: 指定路由策略"""
    print("=" * 60)
    print("示例5: 指定路由策略")
    print("=" * 60)

    client = LLMClient()

    # 创建使用性能优先策略的客户端
    perf_client = client.with_strategy("performance")

    response = perf_client.chat("快速计算 12345 * 67890")
    print(f"响应 (性能优先): {response}")
    print()


def example_get_models():
    """示例6: 查看可用模型"""
    print("=" * 60)
    print("示例6: 查看可用模型")
    print("=" * 60)

    client = LLMClient()

    models = client.get_available_models()
    print("可用模型:")
    for provider, model_list in models.items():
        print(f"  {provider}:")
        for model in model_list[:3]:  # 只显示前3个
            print(f"    - {model}")
        if len(model_list) > 3:
            print(f"    ... 还有 {len(model_list) - 3} 个模型")
    print()


def example_get_stats():
    """示例7: 查看使用统计"""
    print("=" * 60)
    print("示例7: 查看使用统计")
    print("=" * 60)

    client = LLMClient()

    # 先发送一些请求
    client.chat("测试请求1")
    client.chat("测试请求2")

    stats = client.get_stats()
    print("使用统计:")
    for provider, stat in stats.items():
        print(f"  {provider}:")
        print(f"    请求次数: {stat.get('request_count', 0)}")
        print(f"    使用tokens: {stat.get('total_tokens', 0)}")
        print(f"    平均延迟: {stat.get('avg_latency', 0):.2f}秒")
    print()


def example_custom_params():
    """示例8: 自定义参数"""
    print("=" * 60)
    print("示例8: 自定义参数")
    print("=" * 60)

    client = LLMClient()

    # 使用自定义参数
    response = client.chat(
        "用简短的语言解释什么是人工智能",
        temperature=0.3,  # 降低随机性
        max_tokens=200,    # 限制输出长度
    )

    print(f"响应 (temperature=0.3, max_tokens=200): {response}")
    print()


if __name__ == "__main__":
    # 运行所有示例
    examples = [
        example_simple_chat,
        example_multi_turn_chat,
        example_with_details,
        example_specify_provider,
        example_specify_strategy,
        example_get_models,
        example_get_stats,
        example_custom_params,
    ]

    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"示例运行失败: {e}")
            print()

    print("=" * 60)
    print("所有示例运行完成")
    print("=" * 60)
