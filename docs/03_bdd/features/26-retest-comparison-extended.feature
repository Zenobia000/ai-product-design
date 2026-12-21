# Feature 26：複測對照擴充
# 對應 PRD：US-026｜BR-02｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F14。延伸 US-005；判定門檻沿用 PRD Q-002 已決。
# 新增指標只作參考（使用者 2026-12-21 確認，PRD D-007）。
# 新指標的定義為假設（PM 決定 2026-12-21，PRD US-026）；T106 另補 CMPR SRS §6.2 #15 的片段失敗缺口。

@US-026 @BR-02
Feature: 複測對照擴充
  研究員與 PM 在複測對照中看到更多指標與問題變化；
  是否達標仍只依事先定的成功條件判定。

  Background:
    Given v1 與 v2 兩輪真人測試都已完成

  @happy-path @smoke-test
  Scenario: 對照多項指標
    When PM 開啟複測對照
    Then 系統列出兩輪的任務完成率、平均花費時間、求助次數與感受分數
    And 每項指標顯示兩輪數值與差值

  @happy-path
  Scenario Outline: 問題依兩輪結果標示變化
    Given 一個問題在 v1 "<v1>"、在 v2 "<v2>"
    When PM 查看問題變化
    Then 該問題標示為 "<變化>"

    Examples:
      | v1   | v2   | 變化   |
      | 出現 | 未出現 | 已解決 |
      | 出現 | 出現   | 仍存在 |
      | 未出現 | 出現 | 新出現 |

  @edge-case @NFR-02
  Scenario: 新增指標只作參考，不改變判定
    Given v2 的任務完成率未達成功條件，但平均花費時間明顯縮短
    When 系統判定是否達標
    Then 結果為未達標
    And 平均花費時間的變化只列為參考

  @happy-path
  Scenario: 附精華片段
    When PM 查看某個仍存在的問題
    Then 可看到對應的精華片段

  @edge-case
  Scenario: 精華片段不可用時不影響對照與判定
    Given 某個問題的精華片段產生失敗
    When PM 開啟複測對照
    Then 對照與判定照常顯示
    And 該問題標示片段不可用
