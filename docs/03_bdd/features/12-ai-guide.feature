# Feature 12：AI 管家與階段軌
# 對應 PRD：US-012｜BR-01、BR-03、BR-04、BR-06｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍變更（使用者 2026-12-21，PRD D-004）：AI 管家與階段軌納入首版。
# 側欄可放由人按下的決策按鈕，須二次確認、記錄者是人（PRD Q-007 已決）；AI 可提議修改問卷題目與概念書草稿（PRD D-007）。

@US-012 @BR-01 @BR-03 @BR-04 @BR-06
Feature: AI 管家與階段軌
  團隊成員在專案側欄與 AI 管家對話，了解目前進度與下一步，
  也可用文字請 AI 修改草稿；最後的判定、核可與決策仍由人負責。

  Background:
    Given 團隊成員已進入一個專案

  @happy-path @smoke-test
  Scenario: 依專案狀態提示下一步
    Given 專案目前停在需要 PM 核可的步驟
    When 成員開啟 AI 管家側欄
    Then 側欄說明目前所在階段
    And 說明正在等誰做什麼
    And 提供前往下一步的入口

  # 階段只列本輪已實作的切片；上線成效／下一輪（HNDF-3）、首個方案驗證（DIRC-4）完成後再加入（PM 決定 2026-12-21）
  @happy-path
  Scenario Outline: 階段軌依路徑標出目前階段
    Given 專案的路徑是 "<路徑>"
    And 專案目前在 "<目前階段>"
    When 成員開啟專案
    Then 頁首的階段軌依序顯示 "<階段>"
    And 階段軌標出 "<目前階段>" 為目前階段

    Examples:
      | 路徑   | 階段                                                       | 目前階段 |
      | 0→1   | 研究設定、證據判定、方向決策、交接                           | 證據判定 |
      | 1→100 | 測試計畫、AI 預檢、證據判定、改版方案、複測對照、交付         | 改版方案 |

  @happy-path @NFR-02
  Scenario: 請 AI 修改草稿須經確認才存成新版本
    Given 專案有一份可編輯的草稿
    When 成員在輸入框寫下修改指示
    Then AI 提出修改建議，草稿本身尚未改變
    When 成員確認採用這份建議
    Then 草稿存成新版本，前一版保留不變
    And 新版本標示為 AI 修改，並可查到確認者與時間

  @edge-case
  Scenario: 未確認的修改建議不會存檔
    Given AI 已對草稿提出修改建議
    When 成員放棄這份建議
    Then 草稿維持原版本，沒有產生新版本

  @happy-path
  Scenario: 回答專案內容時附可回查的引用
    When 成員詢問 AI 管家專案中的研究發現
    Then 回答中每個關於專案內容的陳述都附引用
    And 成員可從引用回到原始證據或文件

  @sad-path
  Scenario Outline: AI 不能代替人記錄判定、核可或決策
    When 成員要求 AI 管家 "<動作>"
    Then 系統不會由 AI 寫入該紀錄
    And 側欄提供由人完成此步驟的入口

    Examples:
      | 動作                     |
      | 把候選問題判定為支持     |
      | 核可複測版本             |
      | 記錄採用決策             |

  @sad-path
  Scenario: AI 產出的內容不當作真人證據
    Given AI 管家整理了一段研究摘要
    When 成員查看該問題的真人證據
    Then 這段 AI 摘要不會出現在真人證據中

  @sad-path @NFR-01
  Scenario: 機敏資料不送外部模型
    Given 專案中有標為機敏的資料
    When 成員請 AI 管家回答與該資料有關的問題
    Then 機敏內容只在地端處理，沒有被送往外部模型

  @happy-path @NFR-02
  Scenario: 側欄的決策按鈕由人按下並二次確認
    Given AI 管家側欄顯示「確認並送出」按鈕
    When 成員按下該按鈕
    Then 系統先顯示二次確認，列出這個決定的依據與還沒驗證的事
    When 成員確認
    Then 決定被記錄，記錄者是按下按鈕的成員，不是 AI

  @edge-case
  Scenario: 二次確認時取消不會留下紀錄
    Given 成員按下側欄的決策按鈕，畫面顯示二次確認
    When 成員取消
    Then 系統沒有記錄任何決定

  @happy-path
  Scenario Outline: AI 可提議修改問卷題目與概念書草稿
    Given 專案有一份可編輯的 "<草稿>"
    When 成員請 AI 修改這份草稿
    Then AI 提出修改建議，草稿本身尚未改變
    When 成員確認採用這份建議
    Then 草稿存成新版本，並標示為 AI 修改

    Examples:
      | 草稿         |
      | 專家問卷題目 |
      | 概念書草稿   |
