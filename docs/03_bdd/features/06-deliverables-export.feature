# Feature 06：決策報告、主管摘要、PRD 草稿與匯出
# 對應 PRD：US-006｜BR-01、BR-02、BR-03、BR-07｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-006 @BR-01 @BR-02 @BR-03 @BR-07
Feature: 決策報告、主管摘要、PRD 草稿與 Markdown/CSV 匯出
  PM 把核定結果交付客戶與工程。

  Background:
    Given 已有採用決策與其證據

  @happy-path
  Scenario: 產生可編輯的交付草稿
    When PM 要求產生交付物
    Then 系統產生主管摘要、決策報告與需求草稿
    And PM 可編輯這些草稿

  @happy-path @NFR-02
  Scenario: 正式改版 PRD 的需求可逐項回查
    Given 複測已達標且已有採用決策
    When 負責人逐項審核需求並核可
    Then 每項需求可回查問題、版本、測試證據與核可決策
    And 每項需求列出工程驗收條件

  @happy-path
  Scenario: 匯出 Markdown 與 CSV
    When PM 匯出決策報告與 PRD
    Then 取得 Markdown 檔
    When 獲授權者匯出證據索引
    Then 取得 CSV 檔

  @sad-path
  Scenario: 未達標時只能匯出決策報告
    Given 複測未達標
    When PM 嘗試匯出正式改版 PRD
    Then 系統提示條件未滿足
    But 決策報告仍可匯出

  @sad-path @NFR-01
  Scenario: 未授權者不可匯出證據索引
    Given 使用者沒有證據匯出授權
    When 使用者要求匯出 CSV
    Then 匯出被拒絕
