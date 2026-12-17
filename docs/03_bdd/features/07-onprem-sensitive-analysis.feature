# Feature 07：機敏資料地端分析與人工研判降級
# 對應 PRD：US-007｜BR-01、BR-04｜NFR-01、NFR-03
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-007 @BR-01 @BR-04 @NFR-01
Feature: 機敏資料地端分析與人工研判降級
  授權研究員在地端模型分析機敏資料，審查流程與一般案件相同。

  Background:
    Given 專案資料負責人已要求指定資料走地端
    And 研究員獲得授權

  @happy-path
  Scenario: 在核准環境分析機敏資料
    When 研究員在地端分析機敏原型、文字、操作紀錄或影音
    Then 結果沿用與一般案件相同的引用、比對與審核流程
    And 結果標明分析方式為「地端」與來源

  @happy-path @NFR-01
  Scenario: 機敏內容不送外部模型
    When 研究員重複執行地端分析
    Then 機敏內容未被送往外部模型
    And 處理紀錄不含受限制內容

  @sad-path
  Scenario: 地端不可用時改用人工研判
    Given 地端模型目前不可用
    When 研究員要求分析
    Then 系統不改走外部模型
    And 研究員可選擇重試或改用人工研判
    And 人工研判的結果標明分析方式為「人工」

  @sad-path @NFR-03
  Scenario: 達案預算時停止新增計費工作，人工流程可繼續
    Given 本案模型用量已達案預算
    When 研究員要求新的計費模型分析
    Then 系統停止新增計費工作並顯示原因
    But 人工研判流程仍可繼續
