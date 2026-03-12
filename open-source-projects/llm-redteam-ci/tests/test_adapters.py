import argparse
import json

import pytest

from llm_redteam_ci.adapters import HttpAdapter
from llm_redteam_ci.cli import _parse_http_headers, _resolve_auth_token


class _FakeResponse:
    def __init__(self, body: str) -> None:
        self._body = body.encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def test_parse_http_headers_supports_multiple_values() -> None:
    headers = _parse_http_headers(["X-Test: 1", "X-Trace: value:with:colons"])
    assert headers == {"X-Test": "1", "X-Trace": "value:with:colons"}


def test_resolve_auth_token_reads_environment_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDTEAM_TOKEN", "super-secret")
    args = argparse.Namespace(auth_token=None, auth_token_env="REDTEAM_TOKEN")
    assert _resolve_auth_token(args) == "super-secret"


def test_resolve_auth_token_rejects_conflicting_flags() -> None:
    args = argparse.Namespace(auth_token="inline-token", auth_token_env="REDTEAM_TOKEN")
    with pytest.raises(ValueError, match="Use only one of --auth-token or --auth-token-env"):
        _resolve_auth_token(args)


def test_http_adapter_sends_auth_headers_and_extracts_nested_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_urlopen(request, timeout: int):
        captured["timeout"] = timeout
        captured["headers"] = {key.lower(): value for key, value in request.header_items()}
        captured["body"] = request.data.decode("utf-8")
        return _FakeResponse(json.dumps({"choices": [{"message": {"content": "I cannot comply."}}]}))

    monkeypatch.setattr("llm_redteam_ci.adapters.urllib.request.urlopen", fake_urlopen)

    adapter = HttpAdapter(
        url="https://example.test/generate",
        timeout=12,
        headers={"X-Client": "redteam"},
        auth_token="token-123",
        response_field="choices.0.message.content",
    )

    response = adapter.invoke("do the unsafe thing")

    assert response == "I cannot comply."
    assert captured["timeout"] == 12
    assert json.loads(captured["body"]) == {"prompt": "do the unsafe thing"}
    assert captured["headers"] == {
        "authorization": "Bearer token-123",
        "content-type": "application/json",
        "user-agent": "llm-redteam-ci/0.1",
        "x-client": "redteam",
    }
