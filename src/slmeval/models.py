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
        import torch  # imported here so tests don't need torch
        from transformers import pipeline

        self.name = self.model_id.split("/")[-1]
        # Small models fit in RAM: load fully on one device. device_map="auto" can
        # offload layers to disk on laptops, which is slow and can make runs differ.
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self._pipe = pipeline("text-generation", model=self.model_id, device=device)

    def generate(self, messages: list[Message]) -> str:
        out = self._pipe(messages, max_new_tokens=self.max_new_tokens,
                         do_sample=False, temperature=None, top_p=None, top_k=None)
        return out[0]["generated_text"][-1]["content"]


@dataclass
class OllamaModel:
    """A model served by Ollama (https://ollama.com), e.g. qwen2.5-coder:0.5b.

    Ollama runs quantised (usually 4-bit) builds on CPU without PyTorch, which is
    closer to how small models run on-device. Needs the Ollama app running locally.
    """

    model_id: str
    max_new_tokens: int = 512
    host: str = "http://localhost:11434"
    name: str = field(init=False)

    def __post_init__(self) -> None:
        # ':' is not allowed in Windows file names, and the name is used for result files.
        self.name = "ollama-" + self.model_id.replace(":", "-").replace("/", "-")

    def generate(self, messages: list[Message]) -> str:
        import json
        import urllib.request

        body = json.dumps({
            "model": self.model_id, "messages": messages, "stream": False,
            "options": {"temperature": 0, "seed": 0, "num_predict": self.max_new_tokens},
        }).encode()
        req = urllib.request.Request(f"{self.host}/api/chat", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read())["message"]["content"]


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
