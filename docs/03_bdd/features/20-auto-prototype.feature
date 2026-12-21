# Feature 20：自動產生可互動原型
# 對應 PRD：US-020｜BR-03｜NFR-02、NFR-03
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F08。原列 PRD §4.4 範圍外，D-005 移進首版。
# 原型的存放、分享與執行隔離待確認（PRD Q-011、ADR-007）。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。
# 只要有概念書就能產生原型，不需要先記錄「推進」（使用者 2026-12-21，PRD D-008）。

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

  @happy-path @NFR-02
  Scenario: 送去測試須二次確認，記錄者是設計師
    When 設計師按下「確認並送出」把原型送去測試
    Then 系統先顯示二次確認，列出依據與還沒驗證的事
    When 設計師確認
    Then 原型送入測試，記錄者是設計師

  @edge-case
  Scenario: 產生中斷後從中斷處接著產生
    Given 互動原型產生到一半時中斷
    When 流程恢復
    Then 從中斷處接著產生
    And 已完成的部分不重做

  @sad-path
  Scenario: 雲端模型失敗時由人選擇改用地端重試
    Given 產生互動原型時雲端模型失敗
    Then 系統顯示失敗原因，沒有自動改走其他路徑
    When 設計師按下「改用地端重試」
    Then 系統改用地端模型重新執行，並記錄按下的人

  @sad-path @NFR-03
  Scenario: 產生失敗時主動通知專案成員
    Given 設計師發起產生互動原型
    When 產生失敗
    Then 平台內通知發起的設計師與專案其他成員
    And 通知只在平台內，不寄 Email，也不發 Slack

  @happy-path
  Scenario: 尚未記錄方向決策也能產生原型
    Given 專案還沒有記錄任何方向決策
    When 設計師請系統產生視覺提案
    Then 系統照常產生視覺提案

  @sad-path
  Scenario: 沒有概念書時不能產生原型
    Given 另一個專案還沒有產品概念書
    When 設計師請系統產生視覺提案
    Then 系統提示先產出產品概念書
