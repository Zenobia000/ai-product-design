# Feature 04：改版方案提交與 PM 核可複測版本
# 對應 PRD：US-004｜BR-02、BR-03｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-004 @BR-02 @BR-03
Feature: 改版方案提交與 PM 核可複測版本
  設計師提交與問題相連的改版方案，PM 核可後才進入複測。

  Background:
    Given 已有判定為「支持」的問題與其證據

  @happy-path
  Scenario: 設計師提交改版方案
    When 設計師提交改版方案
    Then 方案列出對應問題、證據、改動內容、預期改善與新版原型
    And 方案進入待 PM 核可狀態

  @happy-path
  Scenario: 設計師編輯 AI 草擬的建議
    Given AI 已草擬一份改版建議
    When 設計師修改建議內容並附上自己製作的可測原型
    Then 方案以設計師修改後的版本提交

  @happy-path
  Scenario: PM 核可複測版本
    Given 改版方案待核可
    When PM 核可該方案
    Then 該版本成為可進入複測的版本
    And 核可者與時間被記錄

  @edge-case @NFR-02
  Scenario: 修改已核可版本須重審
    Given 方案已被核可
    When 設計師修改該方案的原型
    Then 新版本需要 PM 重新核可
    And 舊版的核可不適用於新版
