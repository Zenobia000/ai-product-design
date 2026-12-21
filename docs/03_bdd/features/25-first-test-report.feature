# Feature 25：初測報告
# 對應 PRD：US-025｜BR-02、BR-07
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F13。延伸 US-003。
# 初測門檻＝複測門檻：完成比例嚴格大於 70%、至少 5 位；不足 5 位顯示「無法判定（人數不足）」（使用者 2026-12-21，PRD D-008）。T106 另補 RPRT SRS §6.2 #5 的缺口。

@US-025 @BR-02 @BR-07
Feature: 初測報告
  研究員與 PM 查看視覺化的初測報告，每個發現都能回到證據。

  Background:
    Given 真人初測已完成，研究員已判定發現

  @happy-path @smoke-test
  Scenario: 發現依卡住人數排序並連到片段
    When PM 開啟初測報告
    Then 報告顯示卡點熱點圖
    And 發現依卡住的人數由多到少排列
    And 每個發現可連到證據片段與場次回看

  @happy-path
  Scenario: 標出關鍵時刻
    Given 某位受測者說會完成，實際中途放棄
    When 研究員查看該場次
    Then 該時刻標示為關鍵時刻

  @happy-path
  Scenario: 依事先定的成功條件判定是否未達標
    Given 測試計畫已定成功條件
    When 初測結果低於成功條件
    Then 報告標示為未達標

  @edge-case
  Scenario: 真人結果與 AI 觀察分開呈現
    Given 同一個問題同時有真人結果與 AI 觀察
    When PM 查看報告
    Then 真人結果與 AI 觀察分開呈現，並各自標示

  @happy-path
  Scenario Outline: 初測依與複測相同的門檻判定
    Given 初測有 "<有效樣本>" 位有效樣本，其中 "<完成>" 位完成任務
    When 系統判定初測結果
    Then 結果為 "<結果>"

    Examples:
      | 有效樣本 | 完成 | 結果                 |
      | 5        | 4    | 達標                 |
      | 10       | 7    | 未達標               |
      | 5        | 3    | 未達標               |
      | 4        | 4    | 無法判定（人數不足） |

  @happy-path
  Scenario: AI 寫的說明與統計數字一致並附引用
    When PM 查看報告中 AI 寫的說明文字
    Then 說明中的數字與報告的統計結果相同
    And 每個陳述都附可回查的引用

  @edge-case
  Scenario: 資料更新後舊的說明標示過期
    Given 報告產生後，研究員又判定了一個新發現
    When PM 再次開啟報告
    Then 舊的 AI 說明標示為過期

  @happy-path
  Scenario: 標示 AI 內測是否也列了該發現
    When PM 查看一個真人發現
    Then 報告標示 AI 內測是否也列出了這個問題

  @edge-case
  Scenario: 還有場次未判定時標示部分完成
    Given 5 個場次中有 1 個還沒有完成判定
    When PM 開啟初測報告
    Then 報告標示為部分完成，並列出未判定的場次
