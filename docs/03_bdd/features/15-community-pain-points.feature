# Feature 15：社群痛點收集與分群
# 對應 PRD：US-015｜BR-01、BR-06｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F03。
# 社群貼文的正式取得方式、服務條款與個資處理待確認（PRD Q-009）；demo 以種子資料示範。
# 公開社群貼文不算可用真人證據，只能支持補證與假設驗證（使用者 2026-12-21，PRD D-007）。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。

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

  @sad-path
  Scenario: 公開社群貼文不算可用真人證據
    Given 某個痛點群只有公開社群貼文支持
    When PM 想依此痛點把方向決策記為「推進」
    Then 系統提示公開貼文不算可用真人證據
    And PM 可以改記「補證」，或把它當作待驗證的假設

  @happy-path
  Scenario: 引述與原貼文逐字相同
    When 研究員對照痛點群的引述與原貼文
    Then 引述與原貼文的文字逐字相同

  @sad-path @NFR-01
  Scenario: 分級未知的貼文只在地端處理，改標可外送後才走雲端
    Given 新匯入的一批貼文分級為未知
    When 系統整理這批貼文
    Then 這批貼文只在地端處理
    When 資料負責人把這批貼文改標為可外送
    Then 之後的整理可走雲端模型
    And 系統記錄改標的人與時間

  @edge-case
  Scenario: 部分來源讀取失敗時標示部分完成
    Given 匯入的三個來源中有一個讀取失敗
    When 系統完成分群
    Then 結果標示為部分完成
    And 列出讀取失敗的來源

  @sad-path
  Scenario: 雲端模型失敗時由人選擇改用地端重試
    Given 整理痛點群時雲端模型失敗
    Then 系統顯示失敗原因，沒有自動改走其他路徑
    When 研究員按下「改用地端重試」
    Then 系統改用地端模型重新執行，並記錄按下的人
