"""Optional OpenAI-compatible chat-completions provider with bounded retries."""
from __future__ import annotations
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class ProviderConfigurationError(RuntimeError):
    pass


class ProviderRequestError(RuntimeError):
    pass


class OpenAICompatibleProvider:
    def __init__(self, api_key=None, model=None, base_url=None, timeout=None,
                 max_retries=None, max_tokens=None):
        self.api_key = (api_key if api_key is not None else os.getenv("NOKTEBIN_LLM_API_KEY", "")).strip()
        self.model = (model if model is not None else os.getenv("NOKTEBIN_LLM_MODEL", "")).strip()
        self.base_url = (base_url if base_url is not None else os.getenv(
            "NOKTEBIN_LLM_BASE_URL", "https://api.openai.com/v1")).strip().rstrip("/")
        self.timeout = int(timeout if timeout is not None else os.getenv("NOKTEBIN_LLM_TIMEOUT", "60"))
        self.max_retries = max(0, min(int(max_retries if max_retries is not None else os.getenv(
            "NOKTEBIN_LLM_MAX_RETRIES", "2")), 4))
        self.max_tokens = max(256, min(int(max_tokens if max_tokens is not None else os.getenv(
            "NOKTEBIN_LLM_MAX_TOKENS", "1800")), 8192))
        self.max_calls = max(1, min(int(os.getenv("NOKTEBIN_STUDIO_MAX_MODEL_CALLS", "30")), 100))

    @property
    def enabled(self):
        return bool(self.api_key and self.model)

    def _validate(self):
        if not self.api_key:
            raise ProviderConfigurationError("NOKTEBIN_LLM_API_KEY is not configured")
        if not self.model:
            raise ProviderConfigurationError("NOKTEBIN_LLM_MODEL is required")
        parsed = urlparse(self.base_url)
        local_http = parsed.hostname in ("localhost", "127.0.0.1") and parsed.scheme == "http"
        if parsed.scheme != "https" and not local_http:
            raise ProviderConfigurationError("Provider URL must use HTTPS (HTTP only for localhost)")
        if not parsed.netloc:
            raise ProviderConfigurationError("Invalid NOKTEBIN_LLM_BASE_URL")

    @staticmethod
    def _decode_response(data):
        try:
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
            if not isinstance(content, str):
                raise TypeError
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[-1]
                if content.endswith("```"):
                    content = content[:-3].strip()
                if content.lower().startswith("json"):
                    content = content[4:].strip()
            result = json.loads(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError):
            raise ProviderRequestError("Model must return one valid JSON object") from None
        if not isinstance(result, dict):
            raise ProviderRequestError("Model response must be a JSON object")
        return result

    def complete(self, system_prompt, payload):
        self._validate()
        body = json.dumps({
            "model": self.model,
            "temperature": 0.35,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}
            ]
        }, ensure_ascii=False).encode("utf-8")
        req = Request(self.base_url + "/chat/completions", data=body,
                      headers={"Authorization": "Bearer " + self.api_key,
                               "Content-Type": "application/json"}, method="POST")
        for attempt in range(self.max_retries + 1):
            try:
                with urlopen(req, timeout=self.timeout) as response:
                    data = json.loads(response.read().decode("utf-8"))
                return self._decode_response(data)
            except HTTPError as exc:
                retryable = exc.code in (408, 409, 425, 429, 500, 502, 503, 504)
                if retryable and attempt < self.max_retries:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                raise ProviderRequestError(f"Provider returned HTTP {exc.code}") from None
            except (URLError, TimeoutError, OSError):
                if attempt < self.max_retries:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                raise ProviderRequestError("Could not reach the configured model provider") from None
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ProviderRequestError("Provider returned invalid JSON") from None
        raise ProviderRequestError("Provider request failed after retries")
