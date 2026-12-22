# ai-02：陣列無限重複同一個 ID，把上下文撐爆

> 類別：AI｜記錄者：AI科學家｜發生於：T45；`evals/run_eval.py` `dlvr_prepare`｜日期：2026-12-21

## 症狀

DLVR 真模型輸出在第 457 行 JSON 斷掉；`requirements[0].evidence_ids` 一直重複 `"ev-12"` 直到 4,096 token 用完。

## 根因

小模型在受 schema 約束的陣列裡容易陷入重複迴圈；schema 只限制了值（enum），沒限制數量，所以「合法」地一直重複。

## 怎麼修

在 schema 加 `maxItems`：`evidence_ids` 最多＝可引用證據數，`requirements` 最多＝問題數；本地驗證器也補上 `maxItems` 檢查。提示詞加「每個 ID 只列一次」。

## 學到什麼

結構化輸出的每個陣列都要設上限。enum 管得住「寫什麼」，管不住「寫幾次」。

## 給 AI 的處理步驟

1. 輸出 JSON 解析失敗且位置很後面時，打開錄製檔看結尾是否在重複。
2. 找出重複的陣列欄位，在 schema 加 `maxItems`（以輸入實際數量為上限）。
3. 確認本地 `validate()` 也檢查 `maxItems`。
4. 重跑該模組 live 一次確認。
