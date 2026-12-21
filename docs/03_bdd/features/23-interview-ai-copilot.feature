# Feature 23：真人主訪的 AI 副手
# 對應 PRD：US-023｜BR-04、BR-07｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F11。原列 PRD §4.4 範圍外，D-005 移進首版。
# demo 在展示機上現場跑（已安裝地端語音辨識），錄製回放為備援（使用者 2026-12-21，PRD §4.5）；場景描述的行為不變。

@US-023 @BR-04 @BR-07
Feature: 真人主訪的 AI 副手
  研究員主持真人訪談時，由 AI 副手即時協助；
  訪談仍由研究員主持，AI 不直接向受訪者發問。

  Background:
    Given 研究員正在主持一場真人訪談

  @happy-path @smoke-test
  Scenario: 即時逐字稿與訪綱進度
    When 受訪者回答問題
    Then 畫面顯示即時逐字稿
    And 顯示訪綱目前進行到哪一題

  @happy-path
  Scenario: 離題提醒與接話建議由研究員決定是否採用
    Given 對話偏離訪綱
    When AI 副手提出離題提醒與接話建議
    Then 建議標示為 AI 建議
    And 研究員可以採用或忽略

  @sad-path @NFR-01
  Scenario: 轉文字時遮蔽個資，旁聽者只看遮蔽版
    Given 受訪者說出自己的電話號碼
    When 逐字稿產生
    Then 電話號碼在逐字稿中已被遮蔽
    And 旁聽者只看得到遮蔽後的版本

  @sad-path @NFR-01
  Scenario: 訪談內容只在地端處理
    When AI 副手處理訪談內容
    Then 轉錄與建議都在地端進行
    And 送到外部模型的訪談內容為 0 筆
