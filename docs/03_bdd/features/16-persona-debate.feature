# Feature 16：AI 人設正反辯論
# 對應 PRD：US-016｜BR-06
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F04。

@US-016 @BR-06
Feature: AI 人設正反辯論
  PM 讓 AI 人設針對選定痛點正反辯論，找出待驗證的假設；
  人設與辯論內容都是 AI 推測，不當證據。

  Background:
    Given 一個 0→1 專案已選定要解決的痛點

  @happy-path @smoke-test
  Scenario: 依痛點產生人設並進行多輪辯論
    When PM 請系統依選定痛點產生 AI 人設並開始辯論
    Then 系統產生數個 AI 人設，進行多輪正反辯論
    And 以立場光譜呈現各人設的看法
    And 人設與辯論內容都標示為「AI 推測」

  @happy-path
  Scenario: 抽查人設像不像真人
    When 研究員抽查一個人設並記錄「像」或「不像」及理由
    Then 系統保存抽查結果、抽查者與時間

  @happy-path
  Scenario: 沒有共識的論點轉成待驗證假設
    Given 辯論中有一個論點各人設沒有共識
    When PM 把該論點轉成待驗證假設
    Then 該假設可排進專家問卷或訪談大綱

  @sad-path
  Scenario: 辯論內容不能當作證據
    When 成員嘗試把一段辯論內容標記為支持某需求的證據
    Then 系統不接受，並提示這是 AI 推測，需以真人資料驗證
