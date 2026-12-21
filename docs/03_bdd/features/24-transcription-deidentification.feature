# Feature 24：轉錄與去識別化
# 對應 PRD：US-024｜BR-04、BR-07｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F12。US-010 的上游，隨 US-010 改排進本輪。
# demo 的轉錄與遮蔽建議在展示機上現場跑（已安裝地端語音辨識），錄製回放為備援；人臉模糊以示範圖呈現，不安裝人臉偵測工具（使用者 2026-12-21，PRD §4.5）；場景描述的行為不變。

@US-024 @BR-04 @BR-07
Feature: 轉錄與去識別化
  研究員在地端把訪談影音轉成逐字稿並去識別化，確認後才送分析。

  Background:
    Given 已匯入獲授權的訪談錄音與錄影

  @happy-path @smoke-test @NFR-01
  Scenario: 在地端轉錄
    When 研究員開始轉錄
    Then 錄音與錄影在地端轉成逐字稿
    And 送到外部模型的影音內容為 0 筆

  @happy-path
  Scenario: 逐筆確認個資遮蔽建議
    Given 系統對逐字稿提出 3 筆個資遮蔽建議
    When 研究員確認其中 2 筆、修改 1 筆
    Then 3 筆遮蔽都依研究員的決定套用
    And 每筆記錄確認者與時間

  @happy-path
  Scenario: 影片中的人臉模糊
    When 研究員對影片套用人臉模糊
    Then 遮蔽後的影片中人臉已模糊

  @sad-path @NFR-01
  Scenario: 未確認遮蔽的內容不能送分析
    Given 還有遮蔽建議尚未確認
    When 成員嘗試把這份內容送入分析或交付
    Then 系統拒絕，並提示先完成遮蔽確認
