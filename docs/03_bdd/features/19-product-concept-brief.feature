# Feature 19：產品概念書
# 對應 PRD：US-019｜BR-03、BR-06｜NFR-02、NFR-03
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F07。
# 可行性三向＝市場、技術、策略／商業（使用者 2026-12-21 確認）；AI 可提議修改概念書草稿；雲端失敗時由人按「改用地端重試」（使用者 2026-12-21，PRD D-007）。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。
# 產出前採納研究結論是建議、不阻擋；未採納的結論標「還沒驗證」（使用者 2026-12-21，PRD D-008）。

@US-019 @BR-03 @BR-06
Feature: 產品概念書
  PM 產出標明證據的產品概念書，作為方向決策的依據；
  概念書不取代方向決策。

  Background:
    Given 一個 0→1 專案已有痛點、假設、問卷結果與競品資料

  @happy-path @smoke-test
  Scenario: 產出 7 段概念書骨架
    When PM 請系統產出產品概念書
    Then 概念書依序包含 5W1H、人物卡、價值主張、可行性、取捨、MVP 範圍與指標、人機協作
    And 每段標出證據來源與尚未驗證的地方

  @happy-path
  Scenario Outline: 可行性分三個面向標示把握程度
    When PM 查看概念書的可行性段落
    Then "<面向>" 標示為有把握、有風險或還不知道其中之一

    Examples:
      | 面向      |
      | 市場      |
      | 技術      |
      | 策略／商業 |

  @happy-path
  Scenario: AI 推測的內容與相似度報告
    When PM 查看概念書
    Then AI 推測的內容標示為「AI 推測」
    And 概念書附 AI 人設與真人回饋的相似度報告

  @happy-path @NFR-02
  Scenario: 概念書經確認存成新版本，方向仍由 PM 另外記錄
    When PM 編輯並確認概念書
    Then 概念書存成新版本
    And 專案的方向決策不會因此自動產生

  @happy-path @NFR-02
  Scenario: AI 提議修改概念書，經確認才存新版本
    When PM 請 AI 修改概念書的取捨段落
    Then AI 提出修改建議，概念書尚未改變
    When PM 確認採用
    Then 概念書存成新版本，並標示為 AI 修改

  @sad-path @NFR-03
  Scenario: 雲端模型失敗時由人選擇改用地端重試
    Given 產出概念書時雲端模型失敗
    Then 系統顯示失敗原因，沒有自動改走其他路徑
    When PM 按下「改用地端重試」
    Then 系統改用地端模型重新產出

  @happy-path
  Scenario: 概念書的數字都附出處
    When PM 查看概念書中的數字
    Then 每個數字都附出處
    And 沒有出處的數字標示為未驗證

  @edge-case
  Scenario: 沒有真人回饋可比時，相似度標示無法比對
    Given 專案還沒有任何真人回饋
    When 系統產出相似度報告
    Then 報告標示無法比對，不顯示相似度分數

  @happy-path
  Scenario: 不滿意某一段時只重新產出該段
    When PM 要求重新產出「取捨」段落
    Then 只有「取捨」段落重新產出
    And 其他段落維持不變

  @edge-case
  Scenario: 產出中斷後從未完成的段落接著產出
    Given 概念書產出到第四段時中斷
    When 流程恢復
    Then 從第四段接著產出
    And 已完成的前三段不重做

  @edge-case
  Scenario: 尚未採納研究結論也能產出概念書
    Given 專家問卷的研究結論還沒有被採納
    When PM 請系統產出產品概念書
    Then 系統提醒建議先採納研究結論
    And 概念書照常產出，引用未採納結論的地方標示「還沒驗證」
