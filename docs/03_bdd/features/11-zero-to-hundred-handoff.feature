# Feature 11：0→1 接 1→100 與上線後迭代
# 對應 PRD：US-011｜BR-02、BR-03、BR-06、BR-08｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 從自動產生的原型送測時，記錄「推進」與交接可在同一個動作完成（使用者 2026-12-21，看過設計稿第 7、9 頁後決定，PRD US-011、US-020、D-008 (8)）。

@US-011 @BR-02 @BR-03 @BR-06 @BR-08
Feature: 0→1 接 1→100 與上線後迭代
  PM 把核可的 0→1 方向接到 1→100，並開啟後續迭代。

  @happy-path @NFR-02
  Scenario: 帶入 0→1 成果開啟新輪次
    Given 0→1 方向已核可
    When PM 開啟 1→100 的新輪次
    Then 客群、問題、假設、原型連結、成功條件與可查的證據被帶入
    And 帶入項目保留來源版本

  @happy-path
  Scenario: 直接從既有產品開案
    Given 團隊沒有 0→1 專案
    When 團隊以既有產品建立 1→100 專案
    Then 專案可直接進入基準版本與任務登錄

  @happy-path @NFR-02
  Scenario: 上線後登錄成效並開啟下一輪
    Given 改版已上線
    When PM 登錄版本、一項指標、觀察期間與回饋來源
    Then 結果連回原決策
    And PM 可據此開啟下一輪

  @edge-case
  Scenario: 條件不可比時標示限制
    Given 上線前後的指標定義或觀察期間不同
    When PM 檢視上線成效
    Then 系統標示「條件不可比」的限制
    And 不顯示為已改善

  @happy-path @NFR-02
  Scenario: 送測時一併記錄推進並交接
    Given 0→1 專案已有確認過的自動產生原型，尚未記錄「推進」
    And 專案有一筆可用真人證據
    When 成員按「送去測試」並在方向決策確認框填寫理由後確認
    Then 方向決策「推進」與交接在同一個動作完成
    And 新的 1→100 測試帶入該原型版本，並保留來源版本

  @sad-path
  Scenario: 沒有可用真人證據時不能推進，也不能交接
    Given 0→1 專案已有確認過的自動產生原型，尚未記錄「推進」
    And 專案沒有任何可用真人證據
    When 成員按「送去測試」
    Then 確認框提示推進至少要有一筆可用真人證據
    And 不會記錄「推進」，也不會開啟 1→100 測試
