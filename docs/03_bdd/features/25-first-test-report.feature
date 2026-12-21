# Feature 25：初測報告
# 對應 PRD：US-025｜BR-02、BR-07
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F13。延伸 US-003。

@US-025 @BR-02 @BR-07
Feature: 初測報告
  研究員與 PM 查看視覺化的初測報告，每個發現都能回到證據。

  Background:
    Given 真人初測已完成，研究員已判定發現

  @happy-path @smoke-test
  Scenario: 發現依卡住人數排序並連到片段
    When PM 開啟初測報告
    Then 報告顯示卡點熱點圖
    And 發現依卡住的人數由多到少排列
    And 每個發現可連到證據片段與場次回看

  @happy-path
  Scenario: 標出關鍵時刻
    Given 某位受測者說會完成，實際中途放棄
    When 研究員查看該場次
    Then 該時刻標示為關鍵時刻

  @happy-path
  Scenario: 依事先定的成功條件判定是否未達標
    Given 測試計畫已定成功條件
    When 初測結果低於成功條件
    Then 報告標示為未達標

  @edge-case
  Scenario: 真人結果與 AI 觀察分開呈現
    Given 同一個問題同時有真人結果與 AI 觀察
    When PM 查看報告
    Then 真人結果與 AI 觀察分開呈現，並各自標示
