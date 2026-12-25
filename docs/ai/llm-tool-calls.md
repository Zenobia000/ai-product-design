# 內測的模型工具呼叫：為什麼直接用 anthropic SDK

日期：2026-12-25。範圍：內測（1→100）的多輪工具呼叫。0→1 仍走 LiteLLM。

## 結論

內測直接用官方 `anthropic` Python SDK（2.25.0）送出請求。花費上限、用量紀錄、錯誤類別仍由 `agents/common/llm.py` 負責，所以仍是單一出口。

程式：`_import/idea2poc/backend/agents/common/llm_tools.py`。

## 證據

做法：在 `mvp-luke-ready` 容器內（無網路）開一個假 Claude，比對「交給套件的內容」與「實際送出的內容」。型號為 `claude-haiku-5-5` 與 `claude-sonnet-5-6`。**沒有呼叫真實模型**，所以真實 API 是否接受仍待對照測試確認。

| 項目 | LiteLLM 1.113.4 chat（`complete()` 用的） | LiteLLM 1.113.4 原生 Messages | anthropic SDK 2.25.0 |
|---|---|---|---|
| thinking 區塊原順序送回 | 否，thinking 被移到文字之前 | 是 | 是 |
| 工具的 `strict` | 被丟掉 | 保留 | 保留 |
| `cache_control`、`output_config` | 未逐項驗證 | 保留 | 保留 |
| 圖片的 `transformations` | 被丟掉 | 保留 | 保留 |
| 停止原因 | `schema_enforcement_failed` 變成 `stop`；超過長度變成 `length` | 原樣 | 原樣 |
| 400：thinking 簽章無效 | 未測 | **刪掉全部 thinking 再送一次，回報成功** | 直接報錯 |
| 400：`strict` 不被接受 | 未測 | **刪掉全部 `strict` 再送一次，回報成功** | 直接報錯 |
| `anthropic-version` | 未記錄 | `2023-06-01` | `2026-10-21`，與 Node 版的 SDK 1.25.0 相同 |

決定性的是兩列 400：

- 刪 `strict` 要把全域的 `litellm.drop_params` 設為 `False` 才會停；只在單次呼叫設定沒有用。`llm.py` 全域設為 `True`，改掉會影響 0→1。
- 刪 thinking 試過的設定都關不掉（單次與全域 `drop_params`、`LITELLM_RUST=0`）。原始碼：`llms/base_llm/anthropic_messages/transformation.py` 的 `should_retry_anthropic_messages_on_http_error`。
- 後果：對話被改過卻看似成功，1→100 的結果就不能互相比較。

官方規定（查閱日期 2026-12-25）：

- [工具呼叫時 thinking 區塊要原樣送回](https://platform.claude.com/docs/en/build-with-claude/thinking/reference/tool-use)
- [更動先前內容會使 thinking 失效](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks)
- [各種停止原因的處理](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [單價](https://platform.claude.com/docs/en/about-claude/pricing)

## 依賴

| 套件 | 版本 | 關係 |
|---|---|---|
| `anthropic` | 2.25.0（`pyproject.toml` 固定） | 直接，Apache-2.0 |
| `docstring-parser` | 0.18.0（`uv.lock` 鎖定） | 間接，`anthropic` 需要 |

其他套件版本沒有變。`litellm` 保留給 0→1，也用來計算兩條路的費用。映像要重建才會有這兩個套件；沒裝時只有內測的呼叫會失敗。

## 函式

| 函式 | 用途 |
|---|---|
| `ask_until_usable()` | 一步：壞回覆會丟掉重問，回傳回覆、收到的回覆數、重試數、費用。對應內部 API 的 `decide`：回覆數就是 `modelTurns` |
| `append_results()` | 把回覆原樣與工具結果一起加進對話 |
| `converse()` | 只送一次請求（含連線重試），也支援 `json_schema` 輸出，供 `judge` 用 |
| `run_tool_loop()` | 工具就在本程序執行時，跑完整個迴圈 |

- 不自動換備援模型：thinking 屬於寫它的模型，而且中途換模型就不能比較。
- 每次請求前檢查花費上限；拒答與截斷的回覆也要付費，一樣記帳。
- 用量紀錄不含 thinking 與簽章。

| 原因碼 | 情況 | 重試 |
|---|---|---|
| `model_auth_failed` | 401、403、404、沒有金鑰 | 否 |
| `model_quota_exceeded` | 402、餘額不足、Anthropic 端花費上限 | 否 |
| `model_unavailable` | 429、5xx、連不上；其他 400 | 前三種會，最多 2 次；要求等超過 60 秒則不等 |
| `model_timeout` | 408、504、逾時、步驟時限快到 | 逾時會，最多 2 次 |
| `model_refused` | 拒答 | 否 |
| `model_output_invalid` | 截斷、格式不符、沒有可用的工具呼叫 | 重問，連續 3 次就停 |
| `model_context_exceeded` | 對話太長 | 否 |
| `budget_exceeded` | 達到本專案花費上限 | 否 |

## 已知限制

- **不能中途取消**：呼叫是同步的，tester 斷線後，已送出的請求會跑完並計費。契約 §3.3 要求能取消，待與架構師決定。
- 逾時或斷線的請求，Anthropic 可能仍計費，用量紀錄看不到。

## 查證時發現的既有問題（未修改）

- **0→1 的格式檢查**：`complete()` 對 Claude 不送格式約束，所以不會遇到 `schema_enforcement_failed`。`complete_json()` 會自己解析 JSON，截斷的回覆不採用。18 個呼叫處有 12 個沒有傳結構定義，只保證是 JSON，欄位由呼叫端自行處理。
- **0→1 的拒答**：`complete_json()` 不看拒答。假伺服器測試中，拒答會被當成壞 JSON，共送 3 到 4 次並升級到 Sonnet，最後回報「格式不正確」；拒答若附上完整 JSON，會被當成正常結果。
- **額度帳本**：`quota.py` 的帳本檔第一次建立時，若同時有多個呼叫，可能回報 `database is locked`。4 個執行緒同時開始，150 輪有 30 輪出現；帳本已存在時 150 輪都沒有。

## 對照測試（未執行）

`_import/product_hatcher/tests/live/compare.ts`：1 位人設 × 1 個示範站任務，跑原本的 Node 流程。需要使用者同意並自行設定金鑰。

```powershell
npm ci                            # 在 _import/product_hatcher；需要 Node 26 以上
node tests/live/compare.ts plan   # 只看費用，不連線
$env:UXT_ALLOW_PAID = "1"; $env:UXT_MAX_USD = "2"
node --env-file-if-exists=.env tests/live/compare.ts run
```

Sonnet 5.6 估計約 US$0.25（10 回合），用滿 40 回合約 US$1.05。文字大小為實測；回合數、輸出長度與 token 換算是**假設**。
