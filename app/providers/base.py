from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any, Literal


ChunkKind = Literal["text", "thinking", "tool_use", "usage"]


@dataclass(slots=True)
class ProviderRequest:
    model: str
    anthropic_model: str
    anthropic_request: dict[str, Any]
    openai_body: dict[str, Any]


@dataclass(slots=True)
class ProviderChunk:
    kind: ChunkKind
    text: str | None = None
    tool_id: str | None = None
    tool_name: str | None = None
    input_json: str | None = None
    usage: dict[str, Any] = field(default_factory=dict)


class BaseProvider(ABC):
    @abstractmethod
    async def stream_response(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:
        if False:
            yield ProviderChunk(kind="text", text="")


class ProviderRouter(ABC):
    @abstractmethod
    def resolve(self, anthropic_model: str) -> tuple[BaseProvider, str]:
        raise NotImplementedError
