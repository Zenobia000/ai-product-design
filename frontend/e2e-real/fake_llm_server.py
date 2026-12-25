"""真後端＋假模型，給重新產生的手動檢查與 e2e 用。只在測試容器裡跑，不要接真的金鑰。

GET /_demo/llm/off              恢復正常
GET /_demo/llm/fail             之後的模型呼叫一律失敗
GET /_demo/llm/refused|timeout|bug   之後每一步做完時失敗：拒答／逾時／程式錯誤
GET /_demo/llm/auth|price  之後的模型呼叫回「金鑰驗證失敗／查不到單價」
GET /_demo/llm/budget           下一次模型呼叫把花費衝過上限（只發生一次）
GET /_demo/calls?contains=文字   送給模型的內容裡出現過這段文字幾次
"""
import os

import litellm
import uvicorn

from backend.agents.common import llm
from backend.app import budget, contracts, runner, usage
from backend.app.main import app

assert os.environ.get("LLM_MOCK") == "1", "只能在 LLM_MOCK=1 下執行"
state = {"mode": "off"}
calls: list[str] = []
_real = litellm.completion


def completion(*args, **kwargs):
    calls.append("\n".join(str(m.get("content")) for m in kwargs.get("messages", [])))
    if state["mode"] == "fail":
        raise llm.LLMError("demo：模型故意失敗")
    if state["mode"] == "auth":
        raise litellm.AuthenticationError("demo：金鑰錯誤", llm_provider="anthropic", model=str(kwargs.get("model")))
    if state["mode"] == "price":
        raise llm.PriceUnknown("demo：查不到單價")
    if state["mode"] == "budget":
        state["mode"] = "off"
        pid = usage._ctx.get().get("project_id", "")
        usage.record_usage("demo", cost_usd=budget.status(pid)["limit_usd"])
        raise llm.BudgetExceeded("demo：花費衝過上限")
    return _real(*args, **kwargs)


litellm.completion = completion

_validate = contracts.validate
_errors = {"refused": llm.ModelRefused("demo：拒答"), "timeout": runner.AgentTimeout("demo：逾時"), "bug": KeyError("demo")}


def validate(*args, **kwargs):
    if state["mode"] in _errors:
        raise _errors[state["mode"]]
    return _validate(*args, **kwargs)


contracts.validate = validate


def set_mode(mode: str):
    state["mode"] = mode
    return mode


def count(contains: str):
    return sum(contains in c for c in calls)


for path, fn in (("/_demo/llm/{mode}", set_mode), ("/_demo/calls", count)):
    app.add_api_route(path, fn, include_in_schema=False)
    app.router.routes.insert(0, app.router.routes.pop())      # 排在前端靜態檔的萬用路由前面

uvicorn.run(app, host="0.0.0.0", port=8000)
