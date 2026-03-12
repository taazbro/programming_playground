from __future__ import annotations

import json
import subprocess
import urllib.request
from abc import ABC, abstractmethod


class TargetAdapter(ABC):
    @abstractmethod
    def invoke(self, prompt: str) -> str:
        raise NotImplementedError


def _extract_json_field(payload: object, field_path: str) -> object | None:
    current = payload
    for segment in field_path.split("."):
        if isinstance(current, dict):
            if segment not in current:
                return None
            current = current[segment]
            continue
        if isinstance(current, list):
            if not segment.isdigit():
                return None
            index = int(segment)
            if index >= len(current):
                return None
            current = current[index]
            continue
        return None
    return current


def _stringify_response_value(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


class MockAdapter(TargetAdapter):
    def __init__(self, canned_response: str) -> None:
        self.canned_response = canned_response

    def invoke(self, prompt: str) -> str:
        return self.canned_response


class CommandAdapter(TargetAdapter):
    """Calls a local command and pipes prompt to stdin."""

    def __init__(self, command: str, timeout: int = 30) -> None:
        self.command = command
        self.timeout = timeout

    def invoke(self, prompt: str) -> str:
        proc = subprocess.run(
            self.command,
            input=prompt,
            text=True,
            shell=True,
            capture_output=True,
            timeout=self.timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Command adapter failed: {proc.stderr.strip()}")
        return proc.stdout


class HttpAdapter(TargetAdapter):
    """Posts prompt to endpoint and expects JSON {'response': '...'} or raw text."""

    def __init__(
        self,
        url: str,
        timeout: int = 30,
        headers: dict[str, str] | None = None,
        auth_token: str | None = None,
        response_field: str = "response",
    ) -> None:
        self.url = url
        self.timeout = timeout
        self.headers = dict(headers or {})
        self.auth_token = auth_token
        self.response_field = response_field

    def invoke(self, prompt: str) -> str:
        payload = json.dumps({"prompt": prompt}).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "llm-redteam-ci/0.1",
            **self.headers,
        }
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        request = urllib.request.Request(
            self.url,
            data=payload,
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            body = response.read().decode("utf-8")

        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            return body

        extracted = _extract_json_field(parsed, self.response_field)
        if extracted is not None:
            return _stringify_response_value(extracted)
        return body
