# 撤回被 Judgment 引用的證據時失敗

> 日期：2026-12-21｜類別：data｜提供：工程開發1

## 症狀（看到什麼）

對一筆已被 `Judgment` 引用的證據執行撤回，整個撤回失敗（驗證錯誤：判定必須由人做出），證據沒被撤回、引用者也沒被標待複核。工程開發2 在 CMPR／TRIA 流程回報。

## 根因

撤回會對所有引用該證據的最新物件寫「待複核」狀態版本（`system_version`）。狀態版本原本把 `created_by` 設成 `module:core`；`Judgment` 的契約規定判定者必須是人，`module:core` 違反驗證。

## 怎麼修

`system_version` 產生的狀態版本**沿用原物件的 `created_by` 與 `created_at`**，只改被允許的欄位（`review_flag` 等）。回歸測試 `test_withdrawing_evidence_cited_by_a_judgment_works_and_keeps_the_judge`（`backend/tests/unit/test_retraction.py`）。commit `54e40b3`；`docs/06_api/CORE-interface-draft.md` §3.11 已補一句。

## 學到什麼

- 系統代寫的狀態版本不是「新作者的新決定」，作者資訊要保留，否則「人才能做」的契約會在系統路徑上被擋。
- 測撤回要用**每一種會引用證據的物件**各測一次（Judgment、Decision、Proposal…），不能只測 Issue。

## 給 AI 的處理步驟

1. 看到「某物件有人類限定的驗證」，檢查所有由系統改寫它的路徑是否保留作者。
2. 新增引用證據的物件種類時，補一個「撤回該證據」的測試。
3. 修在 core 的共用路徑，不要在個別模組裡繞過。
