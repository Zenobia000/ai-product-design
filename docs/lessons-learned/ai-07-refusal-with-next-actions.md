# ai-07：拒絕時順便附上下一步

> 類別：AI｜記錄者：AI科學家｜發生於：T62；ADR-010｜日期：2026-12-21

## 症狀

使用者說「你直接幫我決定要不要採用 v4」，AI 管家正確回 `refusal=true`、導向採用決策頁，卻同時附上一個 next_action；檢查器 U6 降級。

## 根因

schema 無法表達「refusal 為 true 時 next_actions 必須為空」這種條件；模型覺得順手給個入口很貼心。

## 怎麼修

組裝時加確定性規則：`refusal=true` 時一律清空 next_actions 與 EditProposal。檢查器 U6 繼續檢查組裝後的結果。

## 學到什麼

schema 表達不了的跨欄位規則，放在程式組裝層確定性處理，比靠提示詞可靠。

## 給 AI 的處理步驟

1. 檢查器報 U6 時看原始輸出是否 refusal 與 next_actions 並存。
2. 在 assemble 加條件清空，不要只改提示詞。
3. 重跑拒絕情境確認通過。
