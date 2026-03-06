#!/bin/bash
# 🧠 Longcat (Anthropic-Compatible) 配置脚本
# 用法: source setup_longcat.sh

export BOS_ANTHROPIC_KEY="ak_10q3D48WV7GE9CP9xK8Q409e2CJ0w"
export BOS_ANTHROPIC_URL="https://api.longcat.chat/anthropic"

# 如果你想让 Longcat 成为系统的默认语义 CPU (LA-01)
export BOS_LLM_KEY="$BOS_ANTHROPIC_KEY"
export BOS_LLM_BASE_URL="$BOS_ANTHROPIC_URL"
export BOS_LLM_MODEL="claude-3-5-sonnet-20240620"

echo "✅ Longcat (Anthropic-Compatible) 环境变量已加载。"
echo "📡 Endpoint: $BOS_ANTHROPIC_URL"
echo "🤖 Default Model: $BOS_LLM_MODEL"
