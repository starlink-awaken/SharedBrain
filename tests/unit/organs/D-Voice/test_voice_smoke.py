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
# Test Voice Smoke ≡ Test
# 内涵 ≝ {Test, Voice, Smoke}
# 外延 ≝ {e | e ∈ D-Voice ∧ implements(e, TestVoiceSmoke)}
# 功能 ⊢ {Test_Voice, Voice_Smoke, Smoke_Init}
# =============================================================================

"""Smoke tests for D-Voice domain."""


class TestLanguageCode:
    def test_enum_values(self):
        from organs.D_Voice.organs.voice_recognition import LanguageCode

        assert LanguageCode.EN == "en"
        assert LanguageCode.ZH == "zh"
        assert LanguageCode.AUTO == "auto"


class TestRecognitionConfig:
    def test_default_construction(self):
        from organs.D_Voice.organs.voice_recognition import RecognitionConfig

        cfg = RecognitionConfig()
        assert cfg.language is not None
        assert cfg.model_size == "base"
        assert cfg.device == "cpu"


class TestRecognitionResult:
    def test_creation(self):
        from organs.D_Voice.organs.voice_recognition import RecognitionResult

        result = RecognitionResult(
            text="hello",
            language="en",
            confidence=0.95,
            duration=1.5,
            segments=[],
        )
        assert result.text == "hello"
        assert result.confidence == 0.95
        assert result.is_final is True


class TestWhisperVoiceRecognizer:
    def test_importable(self):
        from organs.D_Voice.organs.voice_recognition import WhisperVoiceRecognizer

        assert WhisperVoiceRecognizer is not None

    def test_construction(self):
        from organs.D_Voice.organs.voice_recognition import WhisperVoiceRecognizer

        recognizer = WhisperVoiceRecognizer()
        assert recognizer is not None
        assert recognizer._is_initialized is False


class TestVoiceIntentParser:
    def test_importable(self):
        from organs.D_Voice.organs.voice_recognition import VoiceIntentParser

        assert VoiceIntentParser is not None

    def test_construction(self):
        from organs.D_Voice.organs.voice_recognition import VoiceIntentParser

        parser = VoiceIntentParser()
        assert parser is not None
        assert parser._patterns is not None
