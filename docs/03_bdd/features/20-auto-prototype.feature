# Feature 20：自動產生可互動原型
# 對應 PRD：US-020｜BR-03｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F08。原列 PRD §4.4 範圍外，D-005 移進首版。
# 原型的存放、分享與執行隔離待確認（PRD Q-011、ADR-007）。

@US-020 @BR-03
Feature: 自動產生可互動原型
  設計師依概念書自動產生可互動原型，確認後送去測試。

  Background:
    Given 專案已有確認過的產品概念書

  @happy-path @smoke-test
  Scenario: 先比較 3 個視覺提案再選定
    When 設計師請系統產生視覺提案
    Then 系統並排顯示 3 個視覺提案
    When 設計師選定其中一個
    Then 系統記錄選定的提案與選定者

  @happy-path
  Scenario: 產出可在瀏覽器操作的互動原型
    Given 設計師已選定一個視覺提案
    When 系統產出互動原型
    Then 原型附畫面清單、可點擊處與示範資料標示
    And 附上與概念書功能的覆蓋對照
    And 原型標示為 AI 產生

  @happy-path @NFR-02
  Scenario: 確認後登錄為原型版本並送去測試
    Given 設計師已修改並確認互動原型
    When 設計師把原型送去測試
    Then 原型登錄為新的原型版本
    And 可在 1→100 的測試計畫中選用這個版本
