# Feature 27：決策紀錄回看
# 對應 PRD：US-027｜BR-02、BR-03、BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F15。

@US-027 @BR-02 @BR-03 @BR-06
Feature: 決策紀錄回看
  團隊成員回看當時凍結的決策卡片，並可問 AI 當時為什麼這樣選。

  Background:
    Given 專案已記錄過一筆決策

  @happy-path @smoke-test
  Scenario: 回看凍結的決策卡片
    When 成員開啟這筆決策
    Then 系統顯示當時的選項、依據的證據、理由、決策者、時間與版本

  @sad-path @NFR-02
  Scenario: 決策卡片事後不可修改
    When 成員嘗試修改這筆決策的理由
    Then 系統拒絕修改
    And 成員可以另記一筆新決策

  @happy-path
  Scenario: 問 AI 當時為什麼這樣選
    When 成員問 AI「上次為什麼選 A」
    Then AI 依決策紀錄回答，並附可回查的引用

  @edge-case
  Scenario: 紀錄裡沒有的理由不自行補上
    Given 決策紀錄沒有寫到某個考量
    When 成員問 AI 這個考量當時怎麼評估
    Then AI 回答查無紀錄，不自行推測當時的理由
