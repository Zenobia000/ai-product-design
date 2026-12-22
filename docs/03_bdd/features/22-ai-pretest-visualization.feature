# Feature 22：AI 內測視覺化
# 對應 PRD：US-022｜BR-02｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F10。延伸 US-002。
# T106 補自 SYNT SRS §6.2 #6 的 BDD 缺口（開始內測、前置不齊、部分失敗）。

@US-022 @BR-02
Feature: AI 內測視覺化
  研究員用視覺化方式查看 AI 內測結果，挑出要給真人測的問題。

  Background:
    Given AI 受測人設已操作過一個原型版本

  @happy-path @smoke-test
  Scenario: 查看 AI 內測的視覺化結果
    When 研究員開啟 AI 內測結果
    Then 系統顯示卡點熱點圖、點擊圖、操作路徑重播與放聲思考內容
    And 這些內容都標示為「AI 觀察」

  @happy-path
  Scenario: 問題清單轉成真人測試的觀察表
    When 研究員把 AI 內測的問題清單轉成觀察表
    Then 觀察表可在真人初測時使用

  @edge-case
  Scenario: 低信心的項目不直接進報告
    Given 問題清單中有一個低信心的項目
    When 研究員產出報告
    Then 該項目只排進真人觀察表，不出現在報告中

  @happy-path @NFR-02
  Scenario: 由研究員開始內測，重複按只跑一次
    Given 原型版本已有畫面清單與可點處
    When 研究員連續按了兩次「開始內測」
    Then 只啟動一次 AI 內測
    And 系統記錄按下的研究員

  @sad-path
  Scenario: 原型缺畫面清單或可點處時不能開始內測
    Given 原型版本缺少畫面清單
    When 研究員按「開始內測」
    Then 系統提示原型缺少畫面清單，不啟動內測

  @edge-case
  Scenario: 部分人設失敗時其餘照常
    Given 3 個 AI 受測人設中有 1 個執行失敗
    When 內測結束
    Then 另外 2 個人設的結果照常顯示
    And 整次內測標示為部分完成，並列出失敗的人設
