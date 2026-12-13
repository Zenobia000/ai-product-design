"""OpenAI 相容 provider：用 httpx.MockTransport 模擬各家 API 的回應，不會真的連網。"""
import json

import httpx
import pytest

from llm import LLMError, OpenAICompatibleProvider, parse_json_reply


def _reply(content: str) -> httpx.Response:
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


def _provider(responses: list, seen: list | None = None, **kw) -> OpenAICompatibleProvider:
    """依序回傳 responses；seen 會收集每次送出的 request body。"""
    queue = list(responses)

    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(json.loads(request.content))
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    client = httpx.Client(transport=httpx.MockTransport(handler))
    return OpenAICompatibleProvider("https://llm.example/v1", "key", "model-x", client=client, **kw)


@pytest.mark.parametrize("content", [
    '{"a": 1}',
    '```json\n{"a": 1}\n```',
    '<think>先想一下……</think>\n```json\n{"a": 1}\n```',
    '好的，結果如下：\n{"a": 1}\n以上。',
    '﻿{"a": 1}',
])
def test_parse_json_reply_handles_common_wrappers(content):
    assert parse_json_reply(content) == {"a": 1}


@pytest.mark.parametrize("content", ["", "沒有 JSON", "[1, 2]", "```json\n{壞掉\n```"])
def test_parse_json_reply_rejects_non_objects(content):
    with pytest.raises(LLMError):
        parse_json_reply(content)


def test_sends_json_mode_and_parses_fenced_reply():
    seen = []
    llm = _provider([_reply('```json\n{"ok": true}\n```')], seen)
    assert llm.chat_json("sys", "user") == {"ok": True}
    assert seen[0]["response_format"] == {"type": "json_object"}
    assert seen[0]["model"] == "model-x"


def test_retries_once_on_bad_json():
    llm = _provider([_reply("抱歉我不會"), _reply('{"ok": 1}')])
    assert llm.chat_json("s", "u") == {"ok": 1}


def test_gives_up_after_max_attempts():
    llm = _provider([_reply("不是 JSON"), _reply("還是不是")])
    with pytest.raises(LLMError):
        llm.chat_json("s", "u")


def test_retries_on_temporary_server_error():
    llm = _provider([httpx.Response(503, text="busy"), _reply('{"ok": 1}')])
    assert llm.chat_json("s", "u") == {"ok": 1}


def test_retries_on_connection_error():
    llm = _provider([httpx.ConnectError("down"), _reply('{"ok": 1}')])
    assert llm.chat_json("s", "u") == {"ok": 1}


def test_does_not_retry_auth_error():
    llm = _provider([httpx.Response(401, text="bad key"), _reply('{"ok": 1}')])
    with pytest.raises(LLMError, match="401"):
        llm.chat_json("s", "u")


def test_falls_back_when_response_format_unsupported():
    seen = []
    rejected = httpx.Response(400, json={"error": {"message": "response_format is not supported",
                                                   "param": "response_format"}})
    llm = _provider([rejected, _reply('{"ok": 1}'), _reply('{"ok": 2}')], seen)
    assert llm.chat_json("s", "u") == {"ok": 1}
    assert "response_format" in seen[0] and "response_format" not in seen[1]
    # 記住供應商不支援，之後不再送
    assert llm.chat_json("s", "u") == {"ok": 2}
    assert "response_format" not in seen[2]


def test_other_400_is_not_treated_as_json_mode_problem():
    llm = _provider([httpx.Response(400, json={"error": {"message": "context too long"}})])
    with pytest.raises(LLMError, match="400"):
        llm.chat_json("s", "u")
    assert llm.use_json_mode
