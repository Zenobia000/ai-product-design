# Feature 08：0→1 啟動
# 對應 PRD：US-008｜BR-01、BR-06
# 索引與標籤約定：../../03_behavior_driven_development_guide.md

@US-008 @BR-01 @BR-06
Feature: 0→1 啟動：構想登錄、資料缺口與草稿
  研究員從產品構想或問題開始 0→1 研究，尚無原型。

  @happy-path
  Scenario: 登錄構想與研究設定
    Given 專案尚無原型
    When 研究員登錄客群、問題、現有替代方案、需求與商業假設、研究方法與判定條件
    Then 0→1 專案被建立

  @happy-path
  Scenario: 加入具來源的資料
    Given 0→1 專案已建立
    When 研究員加入市場、競品與真人資料並註明來源
    Then 資料可被後續判定回查來源

  @sad-path
  Scenario: 材料不足時存草稿並標示缺口
    Given 研究員只有客群與問題
    When 研究員儲存
    Then 專案以草稿保存
    And 缺少的資料被標記為「資料缺口」
