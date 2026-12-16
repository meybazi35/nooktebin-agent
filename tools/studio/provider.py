"""Optional OpenAI-compatible provider. No key or paid service is enabled by default."""
from __future__ import annotations
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class ProviderConfigurationError(RuntimeError):
    pass


class ProviderRequestError(RuntimeError):
    pass


class OpenAICompatibleProvider:
    def __init__(self, api_key=None, model=None, base_url=None, timeout=45):
        self.api_key = (api_key if api_key is not None else os.getenv("NOKTEBIN_LLM_API_KEY", "")).strip()
        self.model = (model if model is not None else os.getenv("NOKTEBIN_LLM_MODEL", "")).strip()
        self.base_url = (base_url if base_url is not None else os.getenv("NOKTEBIN_LLM_BASE_URL", "https://api.openai.com/v1")).strip().rstrip("/")
        self.timeout = timeout
        self.max_calls = int(os.getenv("NOKTEBIN_STUDIO_MAX_MODEL_CALLS", "30"))

    @property
    def enabled(self):
        return bool(self.api_key and self.model)

    def complete(self, system_prompt, payload):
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
        body = json.dumps({
            "model": self.model, "temperature": 0.35,
            "messages": [
                {"role":"system","content":system_prompt},
                {"role":"user","content":json.dumps(payload, ensure_ascii=False)}
            ]
        }, ensure_ascii=False).encode("utf-8")
        req = Request(self.base_url + "/chat/completions", data=body,
                      headers={"Authorization":"Bearer " + self.api_key,
                               "Content-Type":"application/json"}, method="POST")
        try:
            with urlopen(req, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise ProviderRequestError(f"Provider returned HTTP {exc.code}") from None
        except (URLError, TimeoutError, OSError):
            raise ProviderRequestError("Could not reach the configured model provider") from None
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ProviderRequestError("Provider returned invalid JSON") from None
        try:
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
            result = json.loads(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError):
            raise ProviderRequestError("Model must return one JSON object") from None
        if not isinstance(result, dict):
            raise ProviderRequestError("Model response must be a JSON object")
        return result
