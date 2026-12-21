# Feature 17：競品缺口與專家問卷
# 對應 PRD：US-017｜BR-01、BR-06｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F05。
# 外部填答者的身分與資料保存待確認（PRD Q-010）。
# AI 面板可放「寄出問卷」按鈕，須二次確認、記錄者是人（PRD Q-007 已決）；平台不代寄 Email，只產生填答連結（使用者 2026-12-21，PRD D-007）。
# 補自 SRS BDD 缺口（T100b，使用者 2026-12-21 決定 D1-1 中斷後接續、d 改用地端重試、NFR-03 失敗主動通知）。

@US-017 @BR-01 @BR-06
Feature: 競品缺口與專家問卷
  PM 查看競品缺口，並發專家問卷補足證據不夠的地方。

  Background:
    Given 一個 0→1 專案已有待驗證假設與競品資料

  @happy-path @smoke-test
  Scenario: 整理競品缺口
    When PM 查看競品缺口
    Then 系統列出競品功能矩陣、商店評價中的抱怨與機會點
    And 每一項都附來源

  @happy-path
  Scenario: AI 草擬問卷時跳過證據已充足的項目
    Given 有一個假設已有充足證據，另一個假設證據不足
    When AI 草擬專家問卷
    Then 問卷只針對證據不足的假設出題
    And 每題標出要驗證的假設

  @happy-path
  Scenario: 由人確認後產生免註冊連結並回收答案
    Given 研究員已修改並確認問卷
    When 研究員產生免註冊填答連結，並自行轉交給專家
    And 專家填完問卷
    Then 答案存入專案，並標示對應的問卷版本
    And 這份回覆算作可用真人證據

  @edge-case
  Scenario: 平台不代寄問卷 Email
    When 研究員在 AI 面板按下「寄出問卷」並完成二次確認
    Then 系統只產生填答連結，記錄者是研究員
    And 系統沒有代為寄出任何 Email

  @happy-path
  Scenario: AI 提議修改問卷題目，經確認才存新版本
    Given 問卷已有一版題目
    When 研究員請 AI 修改題目
    Then AI 提出修改建議，問卷題目尚未改變
    When 研究員確認採用
    Then 問卷存成新版本，並標示為 AI 修改

  @sad-path @NFR-01
  Scenario: 填答連結只能填答該份問卷
    Given 專家持有一份問卷的填答連結
    When 專家嘗試用該連結讀取專案的其他內容
    Then 系統拒絕，讀到問卷以外內容的次數為 0

  @sad-path
  Scenario Outline: 無法填答的連結
    Given 專家持有一個 "<狀態>" 的填答連結
    When 專家開啟連結
    Then 系統顯示 "<提示>"，不能提交答案

    Examples:
      | 狀態     | 提示       |
      | 已過期   | 連結已過期 |
      | 已被撤銷 | 連結已失效 |

  @edge-case @NFR-02
  Scenario: 同一連結填完後不能重複提交
    Given 專家已用這個連結提交過答案
    When 專家再次開啟同一個連結
    Then 系統顯示已填答，不會再存一份答案

  @sad-path
  Scenario: 雲端模型失敗時由人選擇改用地端重試
    Given 草擬問卷題目時雲端模型失敗
    Then 系統顯示失敗原因，沒有自動改走其他路徑
    When 研究員按下「改用地端重試」
    Then 系統改用地端模型重新執行，並記錄按下的人
