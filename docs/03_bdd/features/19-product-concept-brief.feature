# Feature 19：產品概念書
# 對應 PRD：US-019｜BR-03、BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F07。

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
