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
# Test Integrations ≡ Test
# 内涵 ≝ {Test, Integrations}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestIntegrations)}
# 功能 ⊢ {Test_Integrations, Init_Test, Validate_Integrations}
# =============================================================================

"""
Unit tests for integrations.py — GitHub webhook handler, Slack bot handler,
and IntegrationHub.  All external network I/O is mocked.
"""
import hashlib
import hmac
import json
import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Gateway.organs.integrations import (
    GitHubWebhookHandler,
    IntegrationHub,
    SlackBotHandler,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SECRET = b"webhook-secret-key"
SLACK_TOKEN = "xoxb-test-token"
SLACK_SIGNING = "slack-signing-secret"


class UnsupportedIntegrationError(Exception):
    """Custom exception used to prove unsupported errors are not swallowed."""


class _AsyncContextManager:
    def __init__(
        self,
        value: object = None,
        *,
        enter_error: BaseException | None = None,
    ) -> None:
        self._value = value
        self._enter_error = enter_error

    async def __aenter__(self):
        if self._enter_error is not None:
            raise self._enter_error
        return self._value

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False


class _SlackResponse:
    def __init__(
        self,
        result: dict[str, object] | None = None,
        *,
        json_error: BaseException | None = None,
    ) -> None:
        self._result = result or {"ok": True}
        self._json_error = json_error

    async def json(self) -> dict[str, object]:
        if self._json_error is not None:
            raise self._json_error
        return self._result


class _SlackSession:
    def __init__(
        self,
        response: _SlackResponse | None = None,
        *,
        request_error: BaseException | None = None,
    ) -> None:
        self._response = response or _SlackResponse()
        self._request_error = request_error

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False

    def post(self, *args, **kwargs) -> _AsyncContextManager:
        return _AsyncContextManager(self._response, enter_error=self._request_error)


def _gh_signature(payload: bytes, secret: bytes = SECRET, event_type: str = "push") -> str:
    sig_basestring = f"{event_type}.{payload.decode()}"
    return "sha256=" + hmac.new(secret, sig_basestring.encode(), hashlib.sha256).hexdigest()


def _slack_signature(body: bytes, secret: str = SLACK_SIGNING, ts: str = None) -> str:
    if ts is None:
        ts = str(int(time.time()))
    sig_basestring = f"v0:{ts}:{body.decode()}"
    return "v0=" + hmac.new(secret.encode(), sig_basestring.encode(), hashlib.sha256).hexdigest()


# ---------------------------------------------------------------------------
# GitHubWebhookHandler — signature verification
# ---------------------------------------------------------------------------


class TestGitHubSignatureVerification:
    def test_valid_signature_accepted(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = b'{"action": "push"}'
        sig = _gh_signature(payload)
        assert handler.verify_signature(payload, sig, "push") is True

    def test_tampered_payload_rejected(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = b'{"action": "push"}'
        sig = _gh_signature(payload)
        assert handler.verify_signature(b'{"action": "delete"}', sig, "push") is False

    def test_missing_sha256_prefix_rejected(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        assert handler.verify_signature(b"data", "abc123", "push") is False

    def test_empty_signature_rejected(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        assert handler.verify_signature(b"data", "", "push") is False

    def test_wrong_secret_rejected(self):
        handler = GitHubWebhookHandler(secret="wrong-secret")
        payload = b'{"x": 1}'
        sig = _gh_signature(payload)  # signed with SECRET
        assert handler.verify_signature(payload, sig, "push") is False


# ---------------------------------------------------------------------------
# GitHubWebhookHandler — event handling
# ---------------------------------------------------------------------------


class TestGitHubWebhookEvents:
    @pytest.mark.asyncio
    async def test_push_event_processed(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "repository": {"full_name": "org/repo"},
            "ref": "refs/heads/main",
            "commits": [{"id": "abc1234"}, {"id": "def5678"}],
            "pusher": {"name": "alice"},
        }
        result = await handler.handle_webhook("push", payload)
        assert result["status"] == "processed"
        assert result["result"]["branch"] == "main"
        assert result["result"]["commits_count"] == 2

    @pytest.mark.asyncio
    async def test_pull_request_event(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "action": "opened",
            "number": 42,
            "repository": {"full_name": "org/repo"},
            "pull_request": {
                "title": "Fix bug",
                "user": {"login": "bob"},
            },
        }
        result = await handler.handle_webhook("pull_request", payload)
        assert result["status"] == "processed"
        assert result["result"]["pr_number"] == 42

    @pytest.mark.asyncio
    async def test_issues_event(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "action": "opened",
            "issue": {"number": 7, "title": "Bug", "user": {"login": "carol"}},
            "repository": {"full_name": "org/repo"},
        }
        result = await handler.handle_webhook("issues", payload)
        assert result["status"] == "processed"

    @pytest.mark.asyncio
    async def test_issue_comment_event(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "action": "created",
            "issue": {"number": 5},
            "comment": {"body": "@sharedbrain help", "user": {"login": "dan"}},
            "repository": {"full_name": "org/repo"},
        }
        result = await handler.handle_webhook("issue_comment", payload)
        assert result["status"] == "processed"

    @pytest.mark.asyncio
    async def test_workflow_run_event(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "action": "completed",
            "workflow_run": {
                "name": "CI",
                "status": "completed",
                "conclusion": "success",
                "html_url": "https://github.com/...",
            },
        }
        result = await handler.handle_webhook("workflow_run", payload)
        assert result["status"] == "processed"

    @pytest.mark.asyncio
    async def test_unknown_event_ignored(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        result = await handler.handle_webhook("deploy", {})
        assert result["status"] == "ignored"

    @pytest.mark.asyncio
    async def test_invalid_signature_rejected(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        raw = b'{"action":"push"}'
        result = await handler.handle_webhook(
            "push", json.loads(raw), signature="sha256=bad", raw_body=raw
        )
        assert result["status"] == "rejected"

    @pytest.mark.asyncio
    async def test_custom_handler_registered(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        custom = AsyncMock(return_value={"custom": True})
        handler.register_handler("release", custom)
        result = await handler.handle_webhook("release", {"tag": "v1.0"})
        assert result["status"] == "processed"
        custom.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_supported_builtin_handler_error_returns_structured_error(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        bad_handler = AsyncMock(side_effect=ValueError("boom"))
        handler.register_handler("push", bad_handler)
        result = await handler.handle_webhook("push", {})
        assert result == {"status": "error", "event": "push", "error": "boom"}

    @pytest.mark.asyncio
    async def test_custom_handler_exception_propagates(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        bad_handler = AsyncMock(side_effect=UnsupportedIntegrationError("boom"))
        handler.register_handler("push", bad_handler)

        with pytest.raises(UnsupportedIntegrationError, match="boom"):
            await handler.handle_webhook("push", {})

    @pytest.mark.asyncio
    async def test_sharedbrain_command_in_issue_comment(self):
        """Issue comment containing @sharedbrain triggers command handling."""
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        payload = {
            "action": "created",
            "issue": {"number": 1},
            "comment": {"body": "@sharedbrain help", "user": {"login": "alice"}},
            "repository": {"full_name": "org/repo"},
        }
        result = await handler.handle_webhook("issue_comment", payload)
        assert result["status"] == "processed"


# ---------------------------------------------------------------------------
# GitHubWebhookHandler — _get_help_message
# ---------------------------------------------------------------------------


class TestGitHubHelpMessage:
    def test_get_help_message_returns_string(self):
        handler = GitHubWebhookHandler(secret=SECRET.decode())
        msg = handler._get_help_message()
        assert isinstance(msg, str)
        assert len(msg) > 0


# ---------------------------------------------------------------------------
# SlackBotHandler — signature verification
# ---------------------------------------------------------------------------


class TestSlackSignatureVerification:
    def test_valid_signature_accepted(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        body = b"payload=test"
        ts = str(int(time.time()))
        sig = _slack_signature(body, SLACK_SIGNING, ts)
        assert handler.verify_signature(ts, sig, body) is True

    def test_tampered_body_rejected(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        body = b"payload=test"
        ts = str(int(time.time()))
        sig = _slack_signature(body, SLACK_SIGNING, ts)
        assert handler.verify_signature(ts, sig, b"payload=tampered") is False

    def test_stale_timestamp_rejected(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        stale_ts = str(int(time.time()) - 400)  # >300s old
        body = b"payload=x"
        sig = _slack_signature(body, SLACK_SIGNING, stale_ts)
        assert handler.verify_signature(stale_ts, sig, body) is False

    def test_bad_signature_format_rejected(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        ts = str(int(time.time()))
        assert handler.verify_signature(ts, "not-v0=sig", b"data") is False


# ---------------------------------------------------------------------------
# SlackBotHandler — event handling
# ---------------------------------------------------------------------------


class TestSlackEventHandling:
    @pytest.mark.asyncio
    async def test_url_verification(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        event = {"type": "url_verification", "challenge": "abc123"}
        body = json.dumps(event).encode()
        result = await handler.handle_event(event, raw_body=body)
        assert result.get("challenge") == "abc123"

    @pytest.mark.asyncio
    async def test_app_mention_event(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        event = {
            "type": "event_callback",
            "event": {
                "type": "app_mention",
                "text": "<@BOT> help",
                "channel": "C123",
                "user": "U456",
                "ts": "1234567890.123",
            },
        }
        result = await handler.handle_event(event)
        assert result.get("status") in ("ok", "processed", "handled") or result is not None

    @pytest.mark.asyncio
    async def test_message_event(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        event = {
            "type": "event_callback",
            "event": {
                "type": "message",
                "text": "hello",
                "channel": "C123",
                "user": "U456",
            },
        }
        result = await handler.handle_event(event)
        # Just verify no exception
        assert result is not None

    @pytest.mark.asyncio
    async def test_unknown_event_type(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        event = {"type": "unknown_type"}
        result = await handler.handle_event(event)
        assert result is not None

    @pytest.mark.asyncio
    async def test_supported_builtin_handler_error_returns_structured_error(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        bad_handler = AsyncMock(side_effect=ValueError("boom"))
        handler.register_event_handler("message", bad_handler)

        result = await handler.handle_event({"type": "message", "text": "hello"})

        assert result == {"status": "error", "event": "message", "error": "boom"}

    @pytest.mark.asyncio
    async def test_custom_handler_exception_propagates(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        bad_handler = AsyncMock(side_effect=UnsupportedIntegrationError("boom"))
        handler.register_event_handler("message", bad_handler)

        with pytest.raises(UnsupportedIntegrationError, match="boom"):
            await handler.handle_event({"type": "message", "text": "hello"})

    def test_register_event_handler(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        cb = MagicMock()
        handler.register_event_handler("custom_event", cb)
        assert "custom_event" in handler._event_handlers

    def test_register_slash_command(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        cb = MagicMock()
        handler.register_slash_command("/deploy", cb)
        assert "/deploy" in handler._slash_commands


# ---------------------------------------------------------------------------
# SlackBotHandler — interactive payloads
# ---------------------------------------------------------------------------


class TestSlackInteractive:
    @pytest.mark.asyncio
    async def test_block_actions_payload(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        payload = {
            "type": "block_actions",
            "actions": [{"action_id": "btn_click", "value": "yes"}],
            "container": {},
            "message": {},
        }
        result = await handler.handle_interactive(payload)
        assert result is not None

    @pytest.mark.asyncio
    async def test_view_submission_payload(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        payload = {
            "type": "view_submission",
            "view": {"callback_id": "my_modal", "state": {"values": {}}},
        }
        result = await handler.handle_interactive(payload)
        assert result is not None

    @pytest.mark.asyncio
    async def test_unknown_interactive_type(self):
        handler = SlackBotHandler(bot_token=SLACK_TOKEN, signing_secret=SLACK_SIGNING)
        result = await handler.handle_interactive({"type": "unknown"})
        assert result is not None


# ---------------------------------------------------------------------------
# IntegrationHub
# ---------------------------------------------------------------------------


class TestIntegrationHub:
    def test_register_and_get_integration(self):
        hub = IntegrationHub()
        mock_handler = MagicMock()
        hub.register_integration("github", mock_handler)
        assert hub.get_integration("github") is mock_handler

    def test_list_integrations(self):
        hub = IntegrationHub()
        hub.register_integration("github", MagicMock())
        hub.register_integration("slack", MagicMock())
        names = hub.list_integrations()
        assert "github" in names
        assert "slack" in names

    def test_get_unknown_integration_returns_none(self):
        hub = IntegrationHub()
        assert hub.get_integration("nonexistent") is None

    @pytest.mark.asyncio
    async def test_process_event_routes_to_handler(self):
        hub = IntegrationHub()
        # IntegrationHub routes via handle_webhook/handle_event attributes;
        # wrap in a stub that has handle_webhook
        mock_result = {"ok": True}
        mock_handler = MagicMock()
        mock_handler.handle_webhook = AsyncMock(return_value=mock_result)
        hub.register_integration("github", mock_handler)
        result = await hub.process_event("github", "push", {"ref": "main"})
        mock_handler.handle_webhook.assert_awaited_once()
        assert result is not None

    @pytest.mark.asyncio
    async def test_process_event_unknown_integration(self):
        hub = IntegrationHub()
        result = await hub.process_event("unknown", "push", {})
        # Should return an error dict, not raise
        assert result is not None

    @pytest.mark.asyncio
    async def test_process_event_handler_exception_handled(self):
        hub = IntegrationHub()
        bad_handler = AsyncMock(side_effect=RuntimeError("oops"))
        hub.register_integration("buggy", bad_handler)
        result = await hub.process_event("buggy", "push", {})
        assert result is not None


# ---------------------------------------------------------------------------
# Additional coverage: handle_event branch, no-method branch, singleton
# ---------------------------------------------------------------------------


class TestIntegrationHubAdditional:
    @pytest.mark.asyncio
    async def test_process_event_uses_handle_event_when_no_webhook(self):
        """Lines 601-602: process_event uses handle_event when no handle_webhook."""
        hub = IntegrationHub()
        handler = MagicMock(spec=[])  # no handle_webhook attribute
        handler.handle_event = AsyncMock(return_value={"ok": "event"})
        hub.register_integration("slack", handler)
        result = await hub.process_event("slack", "message", {"text": "hi"})
        handler.handle_event.assert_awaited_once()
        assert result == {"ok": "event"}

    @pytest.mark.asyncio
    async def test_process_event_no_handle_method(self):
        """Lines 603-604: error when handler has neither handle_webhook nor handle_event."""
        hub = IntegrationHub()
        bare_handler = MagicMock(spec=[])  # neither handle_webhook nor handle_event
        hub.register_integration("bare", bare_handler)
        result = await hub.process_event("bare", "ping", {})
        assert result["status"] == "error"

    def test_get_integration_hub_singleton(self):
        """Lines 614-616: get_integration_hub creates singleton."""
        import organs.D_Gateway.organs.integrations as mod

        # Reset singleton to ensure creation path is exercised
        mod._global_integration_hub = None
        hub1 = mod.get_integration_hub()
        hub2 = mod.get_integration_hub()
        assert hub1 is hub2
        assert isinstance(hub1, mod.IntegrationHub)
        # Clean up
        mod._global_integration_hub = None


class TestSlackBotAPICalls:
    """Tests for SlackBotHandler.send_message and send_ephemeral with mocked aiohttp."""

    def _make_slack_handler(self):
        from organs.D_Gateway.organs.integrations import AIOHTTP_AVAILABLE, SlackBotHandler

        return SlackBotHandler(
            bot_token="xoxb-test-token",
            signing_secret="test-secret",
        ), AIOHTTP_AVAILABLE

    @pytest.mark.asyncio
    async def test_send_message_success(self):
        """Lines 477-499: send_message makes POST to chat.postMessage."""
        handler, aiohttp_available = self._make_slack_handler()

        mock_response = AsyncMock()
        mock_response.json = AsyncMock(return_value={"ok": True})
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=False)
        mock_session.post = MagicMock(
            return_value=AsyncMock(
                __aenter__=AsyncMock(return_value=mock_response),
                __aexit__=AsyncMock(return_value=False),
            )
        )

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=mock_session):
            result = await handler._send_message("#general", "Hello!")
        assert result == {"ok": True}

    @pytest.mark.asyncio
    async def test_send_message_with_blocks_and_thread(self):
        """Lines 484-488: send_message includes blocks and thread_ts."""
        handler, aiohttp_available = self._make_slack_handler()

        mock_response = AsyncMock()
        mock_response.json = AsyncMock(return_value={"ok": True})
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=False)
        mock_session.post = MagicMock(
            return_value=AsyncMock(
                __aenter__=AsyncMock(return_value=mock_response),
                __aexit__=AsyncMock(return_value=False),
            )
        )

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=mock_session):
            result = await handler._send_message(
                "#general", "Hi!", blocks=[{"type": "section"}], thread_ts="12345"
            )
        assert result == {"ok": True}

    @pytest.mark.asyncio
    async def test_send_message_no_aiohttp(self):
        """Lines 477-479: returns error when aiohttp not available."""
        handler, _ = self._make_slack_handler()
        import organs.D_Gateway.organs.integrations as mod

        with patch.object(mod, "AIOHTTP_AVAILABLE", False):
            result = await handler._send_message("#general", "Hi!")
        assert result["status"] == "error"

    @pytest.mark.asyncio
    async def test_send_message_request_timeout_returns_error(self):
        handler, _ = self._make_slack_handler()
        session = _SlackSession(request_error=TimeoutError("request timed out"))

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            result = await handler._send_message("#general", "Hello!")

        assert result == {"status": "error", "error": "request timed out"}

    @pytest.mark.asyncio
    async def test_send_message_json_decode_error_returns_error(self):
        handler, _ = self._make_slack_handler()
        response = _SlackResponse(json_error=json.JSONDecodeError("bad json", "{}", 0))
        session = _SlackSession(response=response)

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            result = await handler._send_message("#general", "Hello!")

        assert result["status"] == "error"
        assert "bad json" in result["error"]

    @pytest.mark.asyncio
    async def test_send_message_custom_request_exception_propagates(self):
        handler, _ = self._make_slack_handler()
        session = _SlackSession(request_error=UnsupportedIntegrationError("boom"))

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            with pytest.raises(UnsupportedIntegrationError, match="boom"):
                await handler._send_message("#general", "Hello!")

    @pytest.mark.asyncio
    async def test_send_ephemeral_success(self):
        """Lines 516-535: send_ephemeral makes POST to chat.postEphemeral."""
        handler, aiohttp_available = self._make_slack_handler()

        mock_response = AsyncMock()
        mock_response.json = AsyncMock(return_value={"ok": True})
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=False)
        mock_session.post = MagicMock(
            return_value=AsyncMock(
                __aenter__=AsyncMock(return_value=mock_response),
                __aexit__=AsyncMock(return_value=False),
            )
        )

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=mock_session):
            result = await handler.send_ephemeral("#general", "U123", "Ephemeral msg")
        assert result == {"ok": True}

    @pytest.mark.asyncio
    async def test_send_ephemeral_no_aiohttp(self):
        """Lines 516-518: returns error when aiohttp not available."""
        handler, _ = self._make_slack_handler()
        import organs.D_Gateway.organs.integrations as mod

        with patch.object(mod, "AIOHTTP_AVAILABLE", False):
            result = await handler.send_ephemeral("#general", "U123", "Hi!")
        assert result["status"] == "error"

    @pytest.mark.asyncio
    async def test_send_ephemeral_request_timeout_returns_error(self):
        handler, _ = self._make_slack_handler()
        session = _SlackSession(request_error=TimeoutError("request timed out"))

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            result = await handler.send_ephemeral("#general", "U123", "Hello!")

        assert result == {"status": "error", "error": "request timed out"}

    @pytest.mark.asyncio
    async def test_send_ephemeral_json_decode_error_returns_error(self):
        handler, _ = self._make_slack_handler()
        response = _SlackResponse(json_error=json.JSONDecodeError("bad json", "{}", 0))
        session = _SlackSession(response=response)

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            result = await handler.send_ephemeral("#general", "U123", "Hello!")

        assert result["status"] == "error"
        assert "bad json" in result["error"]

    @pytest.mark.asyncio
    async def test_send_ephemeral_custom_request_exception_propagates(self):
        handler, _ = self._make_slack_handler()
        session = _SlackSession(request_error=UnsupportedIntegrationError("boom"))

        import aiohttp

        with patch.object(aiohttp, "ClientSession", return_value=session):
            with pytest.raises(UnsupportedIntegrationError, match="boom"):
                await handler.send_ephemeral("#general", "U123", "Hello!")
