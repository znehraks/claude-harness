import httpx
import pytest

from app.main import create_app
from app.providers.base import ProviderChunk, ProviderRequest


class StubProvider:
    async def stream_response(self, request: ProviderRequest):
        assert request.model == "qwen3-coder:30b"
        yield ProviderChunk(kind="thinking", text="first think")
        yield ProviderChunk(kind="text", text="done")


class StubRouter:
    def __init__(self):
        self.provider = StubProvider()

    def resolve(self, anthropic_model: str):
        return self.provider, "qwen3-coder:30b"


@pytest.mark.asyncio
async def test_messages_endpoint_streams_anthropic_sse():
    app = create_app(router=StubRouter())

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/v1/messages",
            json={
                "model": "claude-sonnet-4-5",
                "max_tokens": 128,
                "stream": True,
                "messages": [{"role": "user", "content": [{"type": "text", "text": "hi"}]}],
            },
            headers={"accept": "text/event-stream"},
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: content_block_delta" in response.text
    assert "first think" in response.text
    assert "done" in response.text
