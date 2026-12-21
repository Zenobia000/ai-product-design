# Feature 21：AI 受測人設
# 對應 PRD：US-021｜BR-02｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F09。
# AI 人設不計入真人有效樣本（使用者 2026-12-21 確認，PRD D-007）。

@US-021 @BR-02
Feature: AI 受測人設
  研究員依測試計畫的目標族群建立 AI 受測人設；
  人設是 AI 模擬，結果只作待驗假設。

  Background:
    Given 專案已有一份記錄目標族群的測試計畫

  @happy-path @smoke-test
  Scenario: 依目標族群建立人設並標示依據
    When 研究員建立 AI 受測人設
    Then 每個人設標示所依據的真人證據出處
    And 每個人設標示「已校準」或「未校準」

  @happy-path @NFR-01
  Scenario: 匯入自有資料作為人設依據
    Given 團隊有一批分級為機敏的訪談紀錄
    When 研究員匯入這批紀錄作為人設依據
    Then 這批紀錄只在地端處理
    And 以這批紀錄校準過的人設標示為「已校準」

  @sad-path
  Scenario: 人設不能算作真人受測者
    When 研究員查看測試計畫的有效樣本數
    Then AI 受測人設不計入真人有效樣本
