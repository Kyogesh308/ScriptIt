from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T", bound=BaseModel)


class LLMRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    system_prompt: str
    user_prompt: str
    model: str
    temperature: int = 0
    seed: int = 7
    num_ctx: int = 8192


class LLMResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_text: str
    cached: bool = False
    request_hash: str = ""


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, req: LLMRequest) -> LLMResponse: ...


class FakeLLMProvider(LLMProvider):
    """Deterministic fake provider for offline tests (no network)."""

    def __init__(self, responses: dict[str, str] | None = None, default_json: str = "{}") -> None:
        self.responses = responses or {}
        self.default_json = default_json
        self.calls: list[LLMRequest] = []

    def complete(self, req: LLMRequest) -> LLMResponse:
        self.calls.append(req)
        h = hashlib.sha256(req.model_dump_json().encode("utf-8")).hexdigest()
        raw = self.responses.get(h, self.default_json)
        return LLMResponse(raw_text=raw, cached=False, request_hash=h)


class OllamaProvider(LLMProvider):
    def __init__(self, base_url: str = "http://localhost:11434") -> None:
        self.base_url = base_url.rstrip("/")

    def complete(self, req: LLMRequest) -> LLMResponse:
        payload = json.dumps({
            "model": req.model,
            "messages": [
                {"role": "system", "content": req.system_prompt},
                {"role": "user", "content": req.user_prompt},
            ],
            "stream": False,
            "format": "json",
            "options": {"temperature": req.temperature, "seed": req.seed, "num_ctx": req.num_ctx},
        }).encode("utf-8")
        http_req = urllib.request.Request(f"{self.base_url}/api/chat", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(http_req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return LLMResponse(raw_text=data["message"]["content"], request_hash=hashlib.sha256(payload).hexdigest())


def check_cloud_consent(allow_cloud: bool, config_consent: bool, api_key_env: str) -> str:
    """Enforce D-10: --allow-cloud AND cloud.consent=true AND env var present."""
    if not (allow_cloud and config_consent):
        raise PermissionError("E-LLM-002: Cloud LLM requires both --allow-cloud and cloud.consent: true.")
    key = os.environ.get(api_key_env, "")
    if not key:
        raise PermissionError(f"E-LLM-002: Missing API key in environment variable '{api_key_env}'.")
    return key


class ResponseCache:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get_or_call(self, provider: LLMProvider, req: LLMRequest, replay_only: bool = False) -> LLMResponse:
        key = hashlib.sha256(req.model_dump_json().encode("utf-8")).hexdigest()
        cpath = self.cache_dir / f"{key}.json"
        if cpath.exists():
            return LLMResponse(raw_text=cpath.read_text(encoding="utf-8"), cached=True, request_hash=key)
        if replay_only:
            raise KeyError(f"E-LLM-001: Cache miss in --replay mode for {key}")
        resp = provider.complete(req)
        cpath.write_text(resp.raw_text, encoding="utf-8")
        return LLMResponse(raw_text=resp.raw_text, cached=False, request_hash=key)


def json_guard_validate(raw_text: str, schema_cls: type[T]) -> T:
    """Strip markdown fences if present and validate strictly against Pydantic schema."""
    txt = raw_text.strip()
    if txt.startswith("```"):
        lines = txt.splitlines()
        txt = "\n".join(lines[1:-1] if lines[-1].strip().startswith("```") else lines[1:])
    return schema_cls.model_validate_json(txt)
