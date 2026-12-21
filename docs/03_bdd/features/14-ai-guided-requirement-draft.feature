# Feature 14：AI 一次一題反問補齊需求草稿
# 對應 PRD：US-014｜BR-01、BR-06｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F02。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。
# AI 可預擬判定條件，經人確認才算數、研究才能開始（使用者 2026-12-21，PRD D-008）。

@US-014 @BR-01 @BR-06
Feature: AI 一次一題反問補齊需求草稿
  研究員或 PM 在 AI 一次一題的反問下補齊 0→1 需求草稿；
  AI 補上的內容標示為推測，草稿要經人確認才存成新版本。

  Background:
    Given 一個 0→1 專案已有初步的產品想法

  @happy-path @smoke-test
  Scenario: AI 一次只問一題補齊缺口
    Given 需求草稿缺少客群與替代方案
    When 成員開始補齊草稿
    Then AI 一次只提出一個問題
    And 成員回答後 AI 才提出下一題

  @happy-path
  Scenario: AI 補上的假設標示為 AI 推測
    When AI 依現有內容補上一條假設
    Then 該假設標示為「AI 推測」
    And 成員可以修改或刪除這條假設

  @happy-path @NFR-02
  Scenario: 草稿經確認才存成新版本
    Given AI 已補齊草稿中的缺口
    When 成員確認草稿
    Then 草稿存成新版本，前一版保留不變

  @sad-path @NFR-01
  Scenario: 已分析的檔案清單標示分級，機敏檔只在地端
    Given 專案中有一份機敏檔案
    When 成員查看已分析的檔案清單
    Then 清單列出每份檔案及其資料分級
    And 該機敏檔案標示為只在地端分析

  @edge-case
  Scenario: 中斷後從中斷處接著問
    Given AI 已問完兩題、成員都已回答，流程在此中斷
    When 成員回到這份草稿
    Then AI 從第三題接著問
    And 已回答的題目不會重問

  @edge-case
  Scenario: 已有答案的項目不再追問
    Given 草稿已寫明目標客群
    When AI 反問補齊缺口
    Then AI 不會再問目標客群

  @happy-path
  Scenario: AI 預擬判定條件，經確認才算數
    When AI 依草稿預擬一條判定條件
    Then 該判定條件標示為「AI 推測」
    And 成員確認前，研究不能開始
    When 成員確認這條判定條件
    Then 判定條件生效，研究可以開始
