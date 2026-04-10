from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.providers.base import BaseProvider, ProviderChunk, ProviderRequest


class OpenAICompatibleProvider(BaseProvider):
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str | None = None,
        timeout_read: float = 120.0,
        timeout_write: float = 10.0,
        timeout_connect: float = 2.0,
    ) -> None:
        headers: dict[str, str] = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers=headers,
            timeout=httpx.Timeout(
                connect=timeout_connect,
                read=timeout_read,
                write=timeout_write,
                pool=timeout_connect,
            ),
        )

    async def stream_response(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:
        body = dict(request.openai_body)
        body["model"] = request.model
        body["stream"] = True
        async with self._client.stream("POST", "/chat/completions", json=body) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                data = line[6:]
                if data == "[DONE]":
                    break
                payload = json.loads(data)
                for choice in payload.get("choices", []):
                    delta = choice.get("delta", {})
                    reasoning = delta.get("reasoning_content") or delta.get("reasoning")
                    if reasoning:
                        yield ProviderChunk(kind="thinking", text=str(reasoning))
                    if delta.get("content"):
                        yield ProviderChunk(kind="text", text=str(delta["content"]))
                    for tool_call in delta.get("tool_calls", []) or []:
                        function = tool_call.get("function", {})
                        yield ProviderChunk(
                            kind="tool_use",
                            tool_id=tool_call.get("id"),
                            tool_name=function.get("name"),
                            input_json=function.get("arguments"),
                        )


class AnthropicPassthroughProvider(BaseProvider):
    def __init__(
        self,
        *,
        base_url: str,
        auth_token: str | None = None,
        timeout_read: float = 120.0,
        timeout_write: float = 10.0,
        timeout_connect: float = 2.0,
    ) -> None:
        headers: dict[str, str] = {}
        if auth_token:
            headers["x-api-key"] = auth_token
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers=headers,
            timeout=httpx.Timeout(
                connect=timeout_connect,
                read=timeout_read,
                write=timeout_write,
                pool=timeout_connect,
            ),
        )

    async def stream_response(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:
        async with self._client.stream("POST", "/v1/messages", json=request.anthropic_request) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                if line == "data: [DONE]":
                    break
                payload = json.loads(line[6:])
                event_type = payload.get("type")
                if event_type == "content_block_delta":
                    delta = payload.get("delta", {})
                    if delta.get("type") == "thinking_delta":
                        yield ProviderChunk(kind="thinking", text=delta.get("thinking"))
                    elif delta.get("type") == "text_delta":
                        yield ProviderChunk(kind="text", text=delta.get("text"))
