# Feature 16：AI 人設正反辯論
# 對應 PRD：US-016｜BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F04。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。
# 「循環修改直到滿意」引用使用者原話（scope-expansion-round2）。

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

  @sad-path
  Scenario: 還沒選定痛點時不能開始辯論
    Given 另一個 0→1 專案還沒有選定任何痛點
    When PM 嘗試開始辯論
    Then 系統提示先選定要解決的痛點

  @edge-case @NFR-02
  Scenario: 重複按下開始只開一場辯論
    When PM 連續按了兩次開始辯論
    Then 只開始一場辯論

  @happy-path
  Scenario: 不滿意時再辯一輪或改題目
    Given 一場辯論已結束
    When PM 要求再辯一輪，或修改辯論題目後重來
    Then 系統開始新的一輪
    And 前一輪的辯論內容保留可查

  @edge-case
  Scenario: 中斷後從中斷的輪次接著跑
    Given 辯論在第二輪進行中中斷
    When 流程恢復
    Then 從第二輪接著跑
    And 已完成的第一輪不重跑

  @sad-path
  Scenario: 雲端模型失敗時由人選擇改用地端重試
    Given 進行辯論時雲端模型失敗
    Then 系統顯示失敗原因，沒有自動改走其他路徑
    When PM按下「改用地端重試」
    Then 系統改用地端模型重新執行，並記錄按下的人
