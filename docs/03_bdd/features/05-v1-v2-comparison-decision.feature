# Feature 05：v1/v2 對照與採用判定
# 對應 PRD：US-005｜BR-02｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# T106 補自 SRS §6.2 的 BDD 缺口；本檔已綁自動測試的情境未改動，新增情境尚未綁定。
# 有效樣本不足的畫面詞為「無法判定（人數不足）」（使用者 2026-12-21，PRD US-005、US-025）。已綁定的「樣本不足或條件不可比時顯示無法判定」
# 仍寫原因「樣本不足」：步驟文字由自動測試比對程式的原因字串，程式在文件規劃期不改，開始寫程式時一併改詞（T106b 已驗證改詞會讓測試失敗）。
# 「尚未記錄採用決策時不能匯出正式改版 PRD」屬 US-006（FR-DLVR-13），放在本檔是因為 Feature 06 的 Background 已假設有採用決策（T106b）。

@US-005 @BR-02
Feature: v1/v2 對照與採用判定
  研究員與 PM 依事前標準判定是否採用改版。

  Background:
    Given 事前已定義有效樣本、成功條件與門檻

  @happy-path @NFR-02
  Scenario: 兩輪結果對照並判定達標
    Given v1 與 v2 兩輪都有足夠的有效樣本
    When 研究員開啟對照
    Then 畫面顯示兩輪有效樣本、完成數與有效嘗試數、差值與觀察
    And 結果依事前門檻判定為「達標」
    And PM 可記錄採用決策

  @sad-path @edge-case
  Scenario Outline: 樣本不足或條件不可比時顯示無法判定
    Given 對照中 "<情況>"
    When 研究員開啟對照
    Then 結果顯示「無法判定」
    And 顯示原因 "<原因>"

    Examples:
      | 情況               | 原因           |
      | v2 有效樣本不足    | 樣本不足       |
      | 兩輪測試條件不一致 | 測試條件不可比 |

  @happy-path
  Scenario: 無法判定時記錄補測
    Given 結果為「無法判定」
    When 研究員登錄一輪補測
    Then 補測被納入對照並重新判定

  @happy-path @NFR-02
  Scenario: 未改善時決策報告保留結果與限制
    Given v2 未達事前門檻
    When PM 記錄暫緩
    Then 決策報告保留兩輪結果與限制

  @edge-case @NFR-02
  Scenario: v2 出現新問題時決策報告一併記錄
    Given v2 改善了原問題但出現新問題
    When PM 記錄決策
    Then 決策報告保留兩輪結果、新問題與限制

  @sad-path
  Scenario: AI 預檢結果不計入有效樣本
    Given v2 有 4 位真人有效樣本，另有 AI 預檢結果
    When 系統計算 v2 的有效樣本數
    Then 有效樣本數為 4
    And AI 預檢結果不列入計算

  @sad-path
  Scenario: 無法判定時不能直接記錄採用
    Given 結果為「無法判定」
    When PM 嘗試記錄「採用」
    Then 系統不接受，並提示先補測或記錄其他決策

  @sad-path
  Scenario: 有效樣本不足 5 位時顯示無法判定（人數不足）
    Given v2 只有 4 位有效樣本
    When 研究員開啟對照
    Then 結果顯示「無法判定（人數不足）」
    And PM 不能記錄採用

  @sad-path @NFR-02
  Scenario: 尚未記錄採用決策時不能匯出正式改版 PRD
    Given v2 已依事前門檻判定為「達標」
    But PM 尚未記錄採用決策
    When PM 嘗試匯出正式改版 PRD
    Then 系統不接受，並提示先記錄採用決策
    And 仍可匯出決策報告
