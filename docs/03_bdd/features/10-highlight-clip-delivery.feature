# Feature 10：證言對時間點與影片精華片段
# 對應 PRD：US-010｜BR-01、BR-04、BR-07｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 本輪範圍（使用者 2026-12-21，PRD D-005）：影音處理改排進本輪，不再延後（原 2026-12-19 D-003 本輪延後）。
# 上游的地端轉錄與去識別化見 Feature 24（US-024）。開工前須重審 Q-003（影音格式與片段審核範圍）與影音管線歸屬（ADR-008）。

@US-010 @BR-01 @BR-04 @BR-07
Feature: 證言對時間點與影片精華片段
  研究員從發現定位證言與原始影片，交付主管可檢視的片段。

  Background:
    Given 已匯入獲授權的錄影與逐字稿

  @happy-path
  Scenario: 從引文跳到原始影片時間點
    Given 逐字稿具時間資料
    When 研究員點選某則引文
    Then 原始影片定位到對應時間點

  @happy-path
  Scenario: AI 建議剪輯並由研究員核可匯出
    When AI 建議一段剪輯起訖
    And 研究員預覽、調整並核可
    Then 研究員可匯出該片段

  @sad-path
  Scenario: 缺少時間資料時手動補標
    Given 來源缺少時間資料
    When 研究員手動補標時間點
    Then 對齊狀態被標記為「手動」

  @sad-path @NFR-01
  Scenario: 需遮蔽的片段未完成審核不得交付
    Given 某片段含需遮蔽的內容
    When 遮蔽尚未完成或尚未審核
    Then 該片段不可被交付
    When 遮蔽完成且審核通過
    Then 該片段可被交付
