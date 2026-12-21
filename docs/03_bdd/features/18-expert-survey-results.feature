# Feature 18：專家問卷結果統計與證言回查
# 對應 PRD：US-018｜BR-01、BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F06。
# 專家問卷回覆算可用真人證據（使用者 2026-12-21，PRD D-007）。
# 補自 SRS BDD 缺口（T100b）：採納研究結論由人記錄（PRD Q-007）。

@US-018 @BR-01 @BR-06
Feature: 專家問卷結果統計與證言回查
  研究員查看專家問卷的統計結果，並從結論回查填答原文。

  Background:
    Given 一份專家問卷已回收答案

  @happy-path @smoke-test
  Scenario: 查看問卷統計
    When 研究員開啟問卷結果
    Then 系統顯示每題的分數分布與排序結果
    And 顯示填答人數

  @happy-path
  Scenario: 開放題分群可由研究員調整
    When AI 把開放題答案分群
    Then 分群標示為 AI 整理
    And 研究員可以合併、拆分或改名分群

  @happy-path
  Scenario: 從統計結論回查填答原文
    When 研究員點選一個統計結論
    Then 系統列出支撐該結論的填答與原文

  @happy-path
  Scenario: 專家問卷回覆可作為方向決策的真人證據
    Given 一份專家回覆支持某個方向
    When PM 記錄方向決策並引用這份回覆
    Then 這份回覆被計為可用真人證據

  @happy-path @NFR-02
  Scenario: 研究員採納研究結論
    Given 研究員已檢視問卷統計與開放題分群
    When 研究員採納其中一項研究結論並完成二次確認
    Then 系統記錄採納的結論、採納者與時間
    And AI 不會代替研究員採納
