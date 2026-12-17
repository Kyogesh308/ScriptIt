from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import BaseModel

from screenplay_interpreter.llm.interface import (
    FakeLLMProvider,
    LLMRequest,
    ResponseCache,
    check_cloud_consent,
    json_guard_validate,
)


class _DummyOut(BaseModel):
    ok: bool


def test_phase_d_cache_replay_and_json_guard(tmp_path: Path) -> None:
    fake = FakeLLMProvider(default_json='```json\n{"ok": true}\n```')
    cache = ResponseCache(tmp_path / "cache")
    req = LLMRequest(system_prompt="sys", user_prompt="usr", model="fake")
    r1 = cache.get_or_call(fake, req)
    assert r1.cached is False
    r2 = cache.get_or_call(fake, req, replay_only=True)
    assert r2.cached is True
    assert len(fake.calls) == 1
    parsed = json_guard_validate(r2.raw_text, _DummyOut)
    assert parsed.ok is True


def test_phase_d_cloud_consent_guard() -> None:
    with pytest.raises(PermissionError, match="E-LLM-002"):
        check_cloud_consent(False, True, "OPENAI_API_KEY")
