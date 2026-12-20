"""Credential-free JSON client for an already-running loopback model server."""
from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class LocalModelError(RuntimeError):
    """Sanitized local model connection or response error."""


@dataclass(frozen=True)
class LocalModelClient:
    base_url: str
    model: str
    timeout: int = 90

    def __post_init__(self):
        parsed = urlparse((self.base_url or "").strip())
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("local model endpoint must use HTTP or HTTPS")
        if (parsed.hostname or "").lower() not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("only loopback model endpoints are allowed")
        if not parsed.netloc:
            raise ValueError("local model endpoint is invalid")
        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError("model identifier is required")
        if not isinstance(self.timeout, int) or not 1 <= self.timeout <= 600:
            raise ValueError("timeout must be between 1 and 600 seconds")

    def complete_json(self, system_prompt: str, payload: dict) -> dict:
        if not isinstance(system_prompt, str) or not system_prompt.strip():
            raise ValueError("system_prompt is required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")

        body = json.dumps({
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
        }, ensure_ascii=False).encode("utf-8")
        request = Request(
            self.base_url.rstrip("/") + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise LocalModelError(f"local model returned HTTP {exc.code}") from None
        except (URLError, TimeoutError, OSError):
            raise LocalModelError("local model server is unavailable") from None
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise LocalModelError("local model returned invalid response data") from None

        try:
            content = data["choices"][0]["message"]["content"]
            result = json.loads(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError):
            raise LocalModelError("local model response is not valid JSON") from None
        if not isinstance(result, dict):
            raise LocalModelError("local model must return a JSON object")
        return result
