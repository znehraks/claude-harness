from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sse_starlette import EventSourceResponse

from app.config.settings import Settings, get_settings
from app.providers.base import ProviderChunk, ProviderRequest, ProviderRouter
from app.translation.messages import anthropic_messages_to_openai
from app.translation.sse import AnthropicSSEFormatter


def create_router(provider_router: ProviderRouter) -> APIRouter:
    router = APIRouter()

    @router.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @router.post("/v1/messages")
    async def messages(
        request: Request,
        settings: Settings = Depends(get_settings),
    ):
        payload = await request.json()
        _check_auth(request, settings)
        anthropic_model = payload.get("model")
        if not anthropic_model:
            raise HTTPException(status_code=400, detail="model is required")
        provider, routed_model = provider_router.resolve(anthropic_model)
        translated = anthropic_messages_to_openai(payload)
        provider_request = ProviderRequest(
            model=routed_model,
            anthropic_model=anthropic_model,
            anthropic_request=payload,
            openai_body=translated,
        )
        if payload.get("stream", True):
            formatter = AnthropicSSEFormatter(message_id=f"msg_{uuid.uuid4().hex}")
            stream = _stream_chunks(provider.stream_response(provider_request), formatter, anthropic_model)
            return EventSourceResponse(stream, media_type="text/event-stream")
        response_payload = await _collect_chunks(provider.stream_response(provider_request), anthropic_model)
        return JSONResponse(response_payload)

    return router


def _check_auth(request: Request, settings: Settings) -> None:
    if not settings.anthropic_auth_token:
        return
    candidate = request.headers.get("anthropic-auth-token") or request.headers.get("x-api-key")
    if candidate != settings.anthropic_auth_token:
        raise HTTPException(status_code=401, detail="invalid auth token")


async def _stream_chunks(
    chunks: AsyncIterator[ProviderChunk],
    formatter: AnthropicSSEFormatter,
    anthropic_model: str,
) -> AsyncIterator[str]:
    yield formatter.message_start(anthropic_model)
    active_kind: str | None = None
    active_index = -1
    async for chunk in chunks:
        if chunk.kind != active_kind:
            if active_kind == "thinking":
                yield formatter.thinking_stop(active_index)
            elif active_kind == "text":
                yield formatter.text_stop(active_index)
            active_kind = chunk.kind
            active_index += 1
            if chunk.kind == "thinking":
                yield formatter.thinking_start(active_index)
            elif chunk.kind == "text":
                yield formatter.text_start(active_index)
            elif chunk.kind == "tool_use":
                yield formatter.tool_start(
                    active_index,
                    chunk.tool_id or f"tool_{uuid.uuid4().hex}",
                    chunk.tool_name or "tool_call",
                )
        if chunk.kind == "thinking" and chunk.text:
            yield formatter.thinking_delta(active_index, chunk.text)
        elif chunk.kind == "text" and chunk.text:
            yield formatter.text_delta(active_index, chunk.text)
        elif chunk.kind == "tool_use":
            yield formatter.tool_delta(active_index, chunk.input_json or "{}")
            yield formatter.tool_stop(active_index)
            active_kind = None
    if active_kind == "thinking":
        yield formatter.thinking_stop(active_index)
    elif active_kind == "text":
        yield formatter.text_stop(active_index)
    yield formatter.message_stop()
    yield formatter.done()


async def _collect_chunks(
    chunks: AsyncIterator[ProviderChunk],
    anthropic_model: str,
) -> dict[str, Any]:
    content: list[dict[str, Any]] = []
    async for chunk in chunks:
        if chunk.kind == "thinking" and chunk.text:
            content.append({"type": "thinking", "thinking": chunk.text})
        elif chunk.kind == "text" and chunk.text:
            content.append({"type": "text", "text": chunk.text})
        elif chunk.kind == "tool_use":
            content.append(
                {
                    "type": "tool_use",
                    "id": chunk.tool_id or f"tool_{uuid.uuid4().hex}",
                    "name": chunk.tool_name or "tool_call",
                    "input": chunk.input_json or "{}",
                }
            )
    return {
        "id": f"msg_{uuid.uuid4().hex}",
        "type": "message",
        "role": "assistant",
        "model": anthropic_model,
        "stop_reason": "end_turn",
        "content": content,
    }
