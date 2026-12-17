# Feature 02：AI 預檢候選問題
# 對應 PRD：US-002｜BR-01、BR-02｜NFR-02、NFR-03
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-002 @BR-01 @BR-02
Feature: AI 預檢候選問題
  研究員用 AI 預檢安排真人測試要觀察的地方。

  Background:
    Given 專案已有一份完整的測試計畫與原型版本
    And 研究員已授權 AI 預檢的任務範圍

  @happy-path @smoke-test
  Scenario: 啟動預檢並取得候選問題
    When 研究員啟動 AI 預檢
    Then 研究員可查看預檢進度
    And 完成後看到候選問題清單
    And 每個候選問題列出發生位置、步驟與對應版本
    And 每個候選問題被標示為「AI 觀察」

  @edge-case @NFR-02
  Scenario: 重複送出只建立一份結果
    Given 研究員已啟動一次 AI 預檢
    When 研究員以相同條件再次送出預檢
    Then 專案中只存在一份預檢結果

  @sad-path @NFR-03
  Scenario: 預檢失敗後重試
    Given AI 預檢因逾時而失敗
    Then 研究員看到失敗原因
    When 研究員選擇重試
    Then 預檢重新執行並回報進度

  @sad-path
  Scenario: 預檢失敗後改走人工測試
    Given AI 預檢失敗
    When 研究員選擇繼續人工測試
    Then 真人測試流程可照常進行
    And 專案不依賴預檢結果
