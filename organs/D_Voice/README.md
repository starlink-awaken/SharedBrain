---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: @Prime
Layer: D-Voice
Constraint: Must support provider-agnostic voice I/O
Summary: '语音域 - 提供可插拔 STT/TTS、语音会话生命周期管理与 VAD 能力'
Tags:
- voice
- stt
- tts
- audio
Authority: organs/D-Voice/AGENTS.md
---

# D-Voice - 语音域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Voice 实现语音交互层，提供可插拔的 STT（Whisper、Google、Azure）和 TTS 提供者适配器。语音会话通过状态机管理完整生命周期，支持持续监听、语音活动检测（VAD）、可选唤醒词以及会话切换。

语音识别管线将音频流转化为结构化意图，通过 Pydantic 模型标准化输入输出。提供者无关设计确保可在不同 STT/TTS 后端间透明切换，不影响上层业务逻辑。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| VoiceRecognition | `organs/voice_recognition.py` | 语音识别管线入口 |

> **注意**: D-Voice 当前处于最小可用状态，STT/TTS 提供者适配器与会话状态机将在后续迭代中独立为模块。

## BOS-URI 接口

```
bos://voice/session/start     # 启动语音会话
bos://voice/session/stop      # 终止语音会话
bos://voice/session/status    # 查询会话状态
bos://voice/stt/recognize     # 语音转文本
bos://voice/tts/synthesize    # 文本转语音
bos://voice/vad/detect        # 语音活动检测
bos://voice/wakeword/listen   # 唤醒词监听
```

## 架构约束

- 所有 STT/TTS 调用必须通过提供者适配器抽象层，禁止直接耦合具体实现
- 语音会话状态机状态转换必须有明确事件驱动
- VAD 检测结果不得跨会话泄漏
- 音频数据传输使用流式处理，避免大内存缓冲
- 语音意图识别结果使用 Pydantic 模型标准化后传递给 `D-Intelligence`

## 依赖关系

- **被依赖**: `D-Intelligence`（语音意图分类输入）、`D-Gateway`（外部语音接口）
- **依赖于**: `Z-Microkernel`（BOS-URI 路由）、`D-Intelligence`（意图分类）
