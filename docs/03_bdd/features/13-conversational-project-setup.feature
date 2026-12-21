# Feature 13：對話式建立專案
# 對應 PRD：US-013｜BR-01、BR-06｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F01。

@US-013 @BR-01 @BR-06
Feature: 對話式建立專案
  團隊成員用文字或語音說出產品想法並附上材料，系統整理成專案草稿，
  成員確認後才建立專案。

  Background:
    Given 團隊成員已登入並位於首頁

  @happy-path @smoke-test
  Scenario Outline: 用對話說出想法並選擇路徑
    When 成員用 "<方式>" 說出產品想法
    And 選擇路徑 "<路徑>"
    Then 系統整理出一份專案草稿供成員檢視
    And 專案尚未建立

    Examples:
      | 方式 | 路徑   |
      | 文字 | 0→1   |
      | 語音 | 1→100 |

  @happy-path @NFR-02
  Scenario: 成員確認草稿後才建立專案
    Given 系統已整理出專案草稿
    When 成員確認草稿內容
    Then 專案建立完成，並記錄建立者與時間

  @happy-path
  Scenario: 附上多種材料作為專案的起始資料
    When 成員附上文件、錄音、圖片與網址
    Then 每份材料都列在專案草稿中，並標示資料分級

  @sad-path @NFR-01
  Scenario: 機敏與未知分級的材料只在地端分析
    Given 成員附上的材料中有一份分級為機敏、一份分級未知
    When 系統分析這些材料
    Then 這兩份材料只在地端分析
    And 送到外部模型的機敏內容為 0 筆

  @happy-path
  Scenario: 首頁的最近專案顯示目前階段
    Given 成員有數個進行中的專案
    When 成員回到首頁
    Then 最近專案清單顯示每個專案目前所在的階段
