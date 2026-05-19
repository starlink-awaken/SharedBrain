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
# Test Gateway Tool Exception Boundaries ≡ Test
# 内涵 ≝ {Test, Gateway, Tool, Exception, Boundaries}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGatewayToolExceptionBoundaries)}
# 功能 ⊢ {Test_Gateway, Gateway_Tool, Tool_Init}
# =============================================================================


from organs.D_Gateway.tools import mail_tool


def test_decode_header_str_handles_mixed_decoded_parts(monkeypatch):
    monkeypatch.setattr(
        mail_tool,
        "decode_header",
        lambda _: [(b"\xe6\xb5\x8b\xe8\xaf\x95", "utf-8"), (" plain", None)],
    )

    assert mail_tool._decode_header_str("ignored") == "测试 plain"
