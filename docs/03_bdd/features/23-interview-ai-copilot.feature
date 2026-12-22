# Feature 23：真人主訪的 AI 副手
# 對應 PRD：US-023｜BR-04、BR-07｜NFR-01、NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F11。原列 PRD §4.4 範圍外，D-005 移進首版。
# demo 在展示機上現場跑（已安裝地端語音辨識），錄製回放為備援（使用者 2026-12-21，PRD §4.5）；場景描述的行為不變。
# 主訪者畫面預設遮蔽版，可按「看原文」並留紀錄（使用者 2026-12-21，PRD D-008）。T106 另補 INTV SRS §6.2 #4 的缺口。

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

  @happy-path @NFR-01
  Scenario: 主訪者預設看遮蔽版，可按看原文並留紀錄
    Given 逐字稿中有已遮蔽的個資
    Then 主訪者畫面預設顯示遮蔽版
    When 主訪者按「看原文」
    Then 主訪者看到原文
    And 系統記錄按下的人與時間
    And 旁聽者仍只看到遮蔽版

  @sad-path
  Scenario: AI 建議與即時逐字稿不是證據
    When 研究員查看該問題的真人證據
    Then AI 副手的建議與即時逐字稿不會出現在真人證據中

  @sad-path
  Scenario: 地端不可用時訪談照常進行
    Given 地端模型在訪談中變得不可用
    Then 畫面提示 AI 副手暫停
    And 研究員可以照常繼續訪談

  @edge-case @NFR-02
  Scenario: 連線中斷後逐字稿不重複也不遺漏
    Given 訪談中網路短暫中斷後恢復
    When 系統補上中斷期間的逐字稿
    Then 逐字稿沒有重複的段落，也沒有遺漏的段落
