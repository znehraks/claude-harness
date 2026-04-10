from app.translation.messages import anthropic_messages_to_openai


def test_translation_preserves_tool_calls_and_thinking_blocks():
    payload = {
        "model": "claude-sonnet-4-5",
        "messages": [
            {"role": "user", "content": [{"type": "text", "text": "inspect repo"}]},
            {
                "role": "assistant",
                "content": [
                    {"type": "thinking", "thinking": "Need to inspect files first."},
                    {
                        "type": "tool_use",
                        "id": "toolu_1",
                        "name": "Read",
                        "input": {"file_path": "/tmp/example.py"},
                    },
                ],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "toolu_1",
                        "content": "print('hello')",
                    }
                ],
            },
        ],
        "tools": [
            {
                "name": "Read",
                "description": "Read a file.",
                "input_schema": {
                    "type": "object",
                    "properties": {"file_path": {"type": "string"}},
                    "required": ["file_path"],
                },
            }
        ],
    }

    translated = anthropic_messages_to_openai(payload)

    assert translated["model"] == "claude-sonnet-4-5"
    assert translated["tools"][0]["function"]["name"] == "Read"
    assert translated["messages"][1]["tool_calls"][0]["id"] == "toolu_1"
    assert translated["messages"][1]["tool_calls"][0]["function"]["arguments"] == '{"file_path": "/tmp/example.py"}'
    assert translated["messages"][1]["reasoning"] == "Need to inspect files first."
    assert translated["messages"][2]["role"] == "tool"
    assert translated["messages"][2]["tool_call_id"] == "toolu_1"
    assert translated["messages"][2]["content"] == "print('hello')"
