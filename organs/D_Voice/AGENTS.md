---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Voice
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: [organs/D_Voice/README.md]
Keywords: [voice, stt, tts, whisper, audio, vad, voice-session, voice-intent]
---

# 🎙️ D-Voice — 语音域

## ⚡ 快查

- 语音 I/O 抽象 → `interfaces/voice_io.py` / `interfaces/base_voice.py`
- 语音识别 organ → `organs/voice_recognition.py`
- STT provider 抽象 → `stt/stt_provider.py`
- Whisper 适配器 → `stt/whisper_adapter.py`
- TTS provider 抽象 → `tts/tts_provider.py`
- TTS 适配器 → `tts/tts_adapter.py`
- 语音会话生命周期 → `voice_session_manager.py`
- 语音意图消化 → `voice_intent_digestor.py`

## 🗺️ 位置与职责

> `organs/D-Voice/` 是 SharedBrain B-OS 的**语音域**——提供 provider-agnostic 的 STT / TTS、语音会话生命周期管理、VAD 与语音意图分发。所有外部 voice provider（Whisper、其他 TTS engine）通过 `stt_provider.py` / `tts_provider.py` 接口接入，实现可替换。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/base_voice.py` | 基础语音抽象 | 修改 contract |
| `interfaces/voice_io.py` | 语音 I/O 接口 | I/O 边界改动 |
| `organs/voice_recognition.py` | 语音识别 organ | 识别逻辑 |
| `stt/stt_provider.py` | STT provider 接口 | 新 STT engine |
| `stt/whisper_adapter.py` | Whisper 适配器 | Whisper 集成 |
| `tts/tts_provider.py` | TTS provider 接口 | 新 TTS engine |
| `tts/tts_adapter.py` | TTS 适配器 | TTS 集成 |
| `voice_session_manager.py` | 语音会话生命周期 | session 流程 |
| `voice_intent_digestor.py` | 语音意图消化 | 意图分发 |

## ✍️ 操作规范

- 必须 provider-agnostic：所有具体 engine 通过 `*_provider.py` 接口接入
- `BaseMembrane` 模式适用所有 organ 实现
- 跨域调用走 `bos://`：`await self.call_uri("bos://D-Voice/...", {...})`
- 新增 STT/TTS engine → 落 `stt/<name>_adapter.py` 或 `tts/<name>_adapter.py`，实现 provider 接口

## 🔗 依赖关系

- **依赖于**：`nucleus.Z_Microkernel.facades.*`（通过 facade 跨层）
- **被依赖于**：`organs/D-Intelligence/`、`organs/D-Execution/`（语音入口工作流）
- **对外接口**：`bos://D-Voice/<resource>/<action>` URI

## ✅ 验证与测试

```bash
# 单测（如有）
.venv/bin/python -m pytest tests/unit/organs/D-Voice/ -q --override-ini="addopts="

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- 域 README：`organs/D_Voice/README.md`
- 域总览：`organs/AGENTS.md`、根 `AGENTS.md`

## 🔄 如何更新本文件

- 新增 STT/TTS provider → 同步加到「路由表」
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D_Voice/AGENTS.md`
