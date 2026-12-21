# Feature 15：社群痛點收集與分群
# 對應 PRD：US-015｜BR-01、BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F03。
# 社群貼文的正式取得方式、服務條款與個資處理待確認（PRD Q-009）；demo 以種子資料示範。

@US-015 @BR-01 @BR-06
Feature: 社群痛點收集與分群
  研究員把社群討論整理成痛點群，每群附原文引述；
  要解決哪些痛點由人選定。

  Background:
    Given 一個 0→1 專案已匯入社群貼文

  @happy-path @smoke-test
  Scenario: AI 把貼文整理成痛點群
    When 研究員請 AI 整理社群貼文
    Then 系統列出數個痛點群，標示為 AI 整理
    And 每個痛點群附原文引述、來源與抱怨者的類型

  @happy-path
  Scenario: 引述可回查原貼文
    Given 某個痛點群附有一則引述
    When 研究員點選該引述
    Then 系統顯示這則引述所在的原貼文與來源

  @happy-path @NFR-02
  Scenario: 由人選定要解決的痛點並記錄理由
    When PM 選定兩個痛點群作為要解決的痛點並寫下理由
    Then 系統記錄選定的痛點、理由、選定者與時間

  @sad-path
  Scenario: AI 不代替人選定痛點
    When 成員要求 AI 直接選定要解決的痛點
    Then AI 只提出建議，不會記錄任何選定結果
