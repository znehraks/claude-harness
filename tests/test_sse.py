from app.translation.sse import AnthropicSSEFormatter


def test_sse_formatter_emits_text_and_tool_events():
    formatter = AnthropicSSEFormatter(message_id="msg_123")

    events = [
        formatter.message_start("claude-sonnet-4-5"),
        formatter.text_start(index=0),
        formatter.text_delta(index=0, text="hello"),
        formatter.text_stop(index=0),
        formatter.tool_start(index=1, tool_id="toolu_1", name="Read"),
        formatter.tool_delta(index=1, partial_json='{"file_path":"/tmp/x.py"}'),
        formatter.tool_stop(index=1),
        formatter.message_stop(),
        formatter.done(),
    ]

    joined = "".join(events)

    assert 'event: message_start' in joined
    assert '"type":"text"' in joined
    assert '"text":"hello"' in joined
    assert '"type":"tool_use"' in joined
    assert '"name":"Read"' in joined
    assert '"partial_json":"{\\"file_path\\":\\"/tmp/x.py\\"}"' in joined
    assert joined.endswith("data: [DONE]\n\n")
