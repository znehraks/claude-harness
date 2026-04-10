from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


def _event(name: str, data: Any) -> str:
    if isinstance(data, str):
        payload = data
    else:
        payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    return f"event: {name}\ndata: {payload}\n\n"


@dataclass(slots=True)
class AnthropicSSEFormatter:
    message_id: str

    def message_start(self, model: str) -> str:
        return _event(
            "message_start",
            {
                "type": "message_start",
                "message": {
                    "id": self.message_id,
                    "type": "message",
                    "role": "assistant",
                    "model": model,
                    "content": [],
                },
            },
        )

    def text_start(self, index: int) -> str:
        return _event(
            "content_block_start",
            {
                "type": "content_block_start",
                "index": index,
                "content_block": {"type": "text", "text": ""},
            },
        )

    def text_delta(self, index: int, text: str) -> str:
        return _event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": index,
                "delta": {"type": "text_delta", "text": text},
            },
        )

    def text_stop(self, index: int) -> str:
        return _event("content_block_stop", {"type": "content_block_stop", "index": index})

    def thinking_start(self, index: int) -> str:
        return _event(
            "content_block_start",
            {
                "type": "content_block_start",
                "index": index,
                "content_block": {"type": "thinking", "thinking": ""},
            },
        )

    def thinking_delta(self, index: int, text: str) -> str:
        return _event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": index,
                "delta": {"type": "thinking_delta", "thinking": text},
            },
        )

    def thinking_stop(self, index: int) -> str:
        return _event("content_block_stop", {"type": "content_block_stop", "index": index})

    def tool_start(self, index: int, tool_id: str, name: str) -> str:
        return _event(
            "content_block_start",
            {
                "type": "content_block_start",
                "index": index,
                "content_block": {"type": "tool_use", "id": tool_id, "name": name, "input": {}},
            },
        )

    def tool_delta(self, index: int, partial_json: str) -> str:
        return _event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": index,
                "delta": {"type": "input_json_delta", "partial_json": partial_json},
            },
        )

    def tool_stop(self, index: int) -> str:
        return _event("content_block_stop", {"type": "content_block_stop", "index": index})

    def message_stop(self) -> str:
        return _event("message_stop", {"type": "message_stop"})

    def done(self) -> str:
        return _event("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn"}}) + "data: [DONE]\n\n"
