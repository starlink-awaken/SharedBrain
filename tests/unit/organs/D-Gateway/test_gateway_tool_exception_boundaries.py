from __future__ import annotations

from organs.D_Gateway.tools import mail_tool


def test_decode_header_str_handles_mixed_decoded_parts(monkeypatch):
    monkeypatch.setattr(
        mail_tool,
        "decode_header",
        lambda _: [(b"\xe6\xb5\x8b\xe8\xaf\x95", "utf-8"), (" plain", None)],
    )

    assert mail_tool._decode_header_str("ignored") == "测试 plain"
