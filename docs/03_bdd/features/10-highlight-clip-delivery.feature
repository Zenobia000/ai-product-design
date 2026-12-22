# Feature 10：證言對時間點與影片精華片段
# 對應 PRD：US-010｜BR-01、BR-04、BR-07｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 本輪範圍（使用者 2026-12-21，PRD D-005）：影音處理改排進本輪，不再延後（原 2026-12-19 D-003 本輪延後）。
# 上游的地端轉錄與去識別化見 Feature 24（US-024）。開工前須重審 Q-003（影音格式與片段審核範圍）與影音管線歸屬（ADR-008）。
# T106 補自 CLIP SRS §6.2 #4 的 BDD 缺口（AI 建議失敗、重複送出、地端不可用、部分批次）。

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

  @sad-path
  Scenario: AI 建議剪輯失敗時可手動標起訖
    Given AI 建議剪輯起訖失敗或逾時
    Then 系統顯示失敗原因
    And 研究員可手動標示起訖，繼續預覽與核可

  @edge-case @NFR-02
  Scenario: 重複送出同一段剪輯只產生一個片段
    When 研究員對同一段起訖連續送出兩次
    Then 只產生一個片段

  @sad-path @NFR-01
  Scenario: 地端不可用時不改走外部
    Given 需遮蔽的影片只能在地端處理，而地端目前不可用
    When 研究員要求產生片段
    Then 系統顯示地端不可用，不把影片送往外部模型
    And 研究員可稍後重試

  @edge-case
  Scenario: 批次中部分片段被擋時其餘照常
    Given 一批 3 個片段中有 1 個尚未完成遮蔽審核
    When 研究員交付這批片段
    Then 另外 2 個片段照常交付
    And 這批標示為部分完成，並列出被擋的片段
