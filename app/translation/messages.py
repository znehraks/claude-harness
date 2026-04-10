from __future__ import annotations

import json
from typing import Any


def anthropic_messages_to_openai(payload: dict[str, Any]) -> dict[str, Any]:
    translated: dict[str, Any] = {
        "model": payload["model"],
        "messages": [],
        "tools": _convert_tools(payload.get("tools", [])),
    }
    if "max_tokens" in payload:
        translated["max_tokens"] = payload["max_tokens"]
    if "temperature" in payload:
        translated["temperature"] = payload["temperature"]

    system = payload.get("system")
    if isinstance(system, str) and system:
        translated["messages"].append({"role": "system", "content": system})

    for message in payload.get("messages", []):
        role = message["role"]
        if role == "user":
            translated["messages"].extend(_convert_user_message(message))
        elif role == "assistant":
            translated["messages"].append(_convert_assistant_message(message))
        else:
            translated["messages"].append(message)
    return translated


def _convert_tools(tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    converted = []
    for tool in tools:
        converted.append(
            {
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool.get("description", ""),
                    "parameters": tool.get("input_schema", {"type": "object", "properties": {}}),
                },
            }
        )
    return converted


def _convert_assistant_message(message: dict[str, Any]) -> dict[str, Any]:
    content_parts: list[str] = []
    thinking_parts: list[str] = []
    tool_calls: list[dict[str, Any]] = []
    for block in message.get("content", []):
        block_type = block.get("type")
        if block_type == "text":
            content_parts.append(block.get("text", ""))
        elif block_type == "thinking":
            thinking_parts.append(block.get("thinking", ""))
        elif block_type == "tool_use":
            tool_calls.append(
                {
                    "id": block["id"],
                    "type": "function",
                    "function": {
                        "name": block["name"],
                        "arguments": json.dumps(block.get("input", {})),
                    },
                }
            )
    converted: dict[str, Any] = {
        "role": "assistant",
        "content": "\n".join(part for part in content_parts if part) or "",
    }
    if tool_calls:
        converted["tool_calls"] = tool_calls
    if thinking_parts:
        converted["reasoning"] = "\n".join(part for part in thinking_parts if part)
    return converted


def _convert_user_message(message: dict[str, Any]) -> list[dict[str, Any]]:
    converted: list[dict[str, Any]] = []
    text_parts: list[str] = []
    for block in message.get("content", []):
        block_type = block.get("type")
        if block_type == "text":
            text_parts.append(block.get("text", ""))
        elif block_type == "tool_result":
            content = block.get("content", "")
            if isinstance(content, list):
                content = "\n".join(item.get("text", "") for item in content if isinstance(item, dict))
            converted.append(
                {
                    "role": "tool",
                    "tool_call_id": block["tool_use_id"],
                    "content": str(content),
                }
            )
    if text_parts:
        converted.insert(0, {"role": "user", "content": "\n".join(part for part in text_parts if part)})
    return converted
