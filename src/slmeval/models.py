"""Model wrappers. Every model takes chat messages and returns text."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

Message = dict[str, str]  # {"role": "system"|"user"|"assistant", "content": "..."}


class Model(Protocol):
    name: str

    def generate(self, messages: list[Message]) -> str: ...


@dataclass
class HFModel:
    """A Hugging Face chat model run locally, e.g. Qwen/Qwen2.5-Coder-0.5B-Instruct."""

    model_id: str
    max_new_tokens: int = 512
    name: str = field(init=False)

    def __post_init__(self) -> None:
        from transformers import pipeline  # imported here so tests don't need torch

        self.name = self.model_id.split("/")[-1]
        self._pipe = pipeline("text-generation", model=self.model_id, device_map="auto")

    def generate(self, messages: list[Message]) -> str:
        out = self._pipe(messages, max_new_tokens=self.max_new_tokens, do_sample=False)
        return out[0]["generated_text"][-1]["content"]


@dataclass
class FakeModel:
    """Returns scripted replies in order. Used by tests and to check the pipeline end to end."""

    replies: list[str]
    name: str = "fake"
    calls: list[list[Message]] = field(default_factory=list)

    def generate(self, messages: list[Message]) -> str:
        self.calls.append(list(messages))
        return self.replies[min(len(self.calls) - 1, len(self.replies) - 1)]


def timed(model: Model, messages: list[Message]) -> tuple[str, float]:
    start = time.perf_counter()
    text = model.generate(messages)
    return text, time.perf_counter() - start
