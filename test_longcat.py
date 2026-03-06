import os
import sys

# 设置 Longcat 环境变量
os.environ["BOS_LLM_KEY"] = "ak_10q3D48WV7GE9CP9xK8Q409e2CJ0w"
os.environ["BOS_LLM_BASE_URL"] = "https://api.longcat.chat/anthropic"
os.environ["BOS_LLM_MODEL"] = "claude-3-5-sonnet-20241022"

# 确保能找到微内核模块
sys.path.insert(0, os.getcwd())

from nucleus.Z_Microkernel.organs.llm_adapter import StandardAdapter

def run_test():
    print("="*50)
    print("🐱 测试 Longcat (Anthropic-Compatible) 节点连接 🐱")
    print("="*50)
    
    adapter = StandardAdapter()
    print(f"🔗 侦测到协议: {adapter.protocol}")
    print(f"🌐 终端地址: {adapter.base_url}")
    print(f"🤖 目标模型: {adapter.model_name}")
    print("-" * 50)
    
    prompt = "请用一句简短、优美的话描述你作为 AI 助手的核心特质，并说明你使用的是什么底层模型技术（如果知道的话）。"
    print(f"🗣️ [User]: {prompt}")
    print("⏳ 正在跨越微内核调用远端 API...\n")
    
    try:
        result = adapter.chat(prompt=prompt)
        print(f"💡 [{adapter.model_name}]: {result.get('response')}")
        print("-" * 50)
        print(f"📊 算力消耗 (Tokens): {result.get('usage')}")
        print("✅ 测试成功！物理链路已完全打通。")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    run_test()
