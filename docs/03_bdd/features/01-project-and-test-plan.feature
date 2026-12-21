# Feature 01：建立原型與測試計畫
# 對應 PRD：US-001｜BR-01、BR-02｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-001 @BR-01 @BR-02
Feature: 建立原型與測試計畫
  研究員要讓團隊有共同的比較基準。

  Background:
    Given 研究員已在專案中

  @happy-path
  Scenario: 記錄完整的原型與測試計畫
    When 研究員登錄目標族群、問題、原型版本、核心任務、樣本條件、成功條件與複測門檻
    Then 測試計畫被儲存
    And 計畫可被團隊成員查閱

  @happy-path
  Scenario: 資料不完整時先存草稿
    Given 研究員尚未決定複測門檻
    When 研究員儲存計畫
    Then 計畫以草稿狀態保存
    And 缺漏的項目被標示

  @happy-path @NFR-02
  Scenario: 開始測試時保留當輪版本
    Given 測試計畫已完整
    When 研究員開始第一輪測試
    Then 該輪使用的計畫內容被固定保存

  @edge-case @NFR-02
  Scenario: 變更測試條件須另存新版
    Given 第一輪測試已開始
    When 研究員修改樣本條件
    Then 修改結果被另存為新版本
    And 第一輪的計畫內容維持不變
