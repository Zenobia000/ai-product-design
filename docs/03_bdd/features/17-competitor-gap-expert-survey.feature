# Feature 17：競品缺口與專家問卷
# 對應 PRD：US-017｜BR-01、BR-06｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F05。
# 外部填答者的身分與資料保存待確認（PRD Q-010）；AI 面板內是否放「寄出問卷」按鈕待確認（PRD Q-007）。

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
  Scenario: 由人確認後寄出免註冊連結並回收答案
    Given 研究員已修改並確認問卷
    When 研究員把免註冊填答連結寄給專家
    And 專家填完問卷
    Then 答案存入專案，並標示對應的問卷版本

  @sad-path @NFR-01
  Scenario: 填答連結只能填答該份問卷
    Given 專家持有一份問卷的填答連結
    When 專家嘗試用該連結讀取專案的其他內容
    Then 系統拒絕，讀到問卷以外內容的次數為 0
