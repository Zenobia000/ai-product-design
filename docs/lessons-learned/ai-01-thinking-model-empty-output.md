# ai-01：Thinking 版模型的思考 token 吃光上下文，回傳空白

> 類別：AI｜記錄者：AI科學家｜發生於：T45；`evals/README.md` §2.5｜日期：2026-12-21

## 症狀

PREC、DLVR 用 `qwen3-vl:8b` 跑真模型時，回傳的 JSON 是空字串（`Expecting value: line 1 column 1`）；錄製檔顯示 `tokens=4096`，剛好等於 context 上限。DIRC 能過但要約 74 秒。連問「天空什麼顏色」也要 20～30 秒、1,500 個 token。

## 根因

Ollama 的預設標籤 `qwen3-vl:8b` 是 **Thinking 版**（`ollama show` 顯示 `renderer qwen3-vl-thinking`）。它每次回答前先產生 1,000～1,600 個看不見的思考 token，輸入稍長就把 4,096 的 context 用完，答案來不及寫。`think:false`、`/no_think`、LiteLLM 的 `reasoning_effort` 都關不掉。

## 怎麼修

改用官方 Instruct 標籤 `qwen3-vl:8b-instruct`（`renderer qwen3-vl-instruct`，沒有 thinking 能力）。速度約快 10 倍，PREC＋DIRC＋DLVR 一輪從約 4 分鐘降到 31 秒，3/3 通過。`configs/model-routing.yaml` 與 `local-model-recommendation.md` 都改成 instruct 版。

## 學到什麼

同一個模型名稱的不同標籤，可能是完全不同的變體；選型時要看 `ollama show` 的 renderer 和 capabilities，不能只看名稱。回應「空白＋token 數剛好等於 context」幾乎就是上下文被吃光。

## 給 AI 的處理步驟

1. 看錄製檔或回應的 `tokens`／`completion_tokens`：若等於 context 上限（例如 4096），先懷疑思考或重複耗盡上下文。
2. `ollama show <模型>`：看 `renderer`、`Capabilities` 有沒有 `thinking`。
3. 先試 `think:false`（Ollama 原生 API）；無效就找同家族的 instruct／non-thinking 標籤。
4. 換模型前先問 PM（不得擅自下載其他模型）。
5. 換完重跑 `evals/run_eval.py --live` 三輪比較耗時與檢查器結果。
