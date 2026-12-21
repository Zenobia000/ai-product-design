# Feature 09：PM 核可方向與首個原型／試用結果登錄
# 對應 PRD：US-009｜BR-03、BR-06｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-009 @BR-03 @BR-06
Feature: PM 核可方向與首個原型/試用結果登錄
  PM 根據證據核可方向，再驗證第一個方案。

  Background:
    Given 0→1 專案已有市場、競品與真人資料

  @happy-path @NFR-02
  Scenario: 檢視證據並記錄方向決策
    When PM 開啟方向決策
    Then 畫面呈現支持、反對與未知
    When PM 選擇「推進」並填寫理由
    Then 方向決策與理由被記錄

  @happy-path @NFR-02
  Scenario Outline: 其他方向決策
    When PM 選擇 "<決策>" 並填寫理由
    Then 專案記錄 "<決策>"

    Examples:
      | 決策 |
      | 轉向 |
      | 補證 |
      | 停止 |

  @edge-case
  Scenario: 核可推進與假設成立分開記錄
    Given PM 已核可推進
    Then 專案不因此把任何假設標為「成立」
    And 假設的判定需另有證據與判定紀錄

  @happy-path
  Scenario: 登錄首個原型或試用方案與真人結果
    When PM 登錄首個原型或試用方案及真人結果
    Then 系統形成首版需求與待驗條件
    And 實際試用行為或交易可作為商業訊號被記錄
