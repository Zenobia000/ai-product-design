# Feature 03：整理真人觀察與證據判定
# 對應 PRD：US-003｜BR-02、BR-04、BR-06｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 可用真人證據＝真人觀察或專家問卷回覆，1→100 的真人判定也適用；公開社群貼文與 AI 觀察不算（使用者 2026-12-21，PRD US-003、D-007）。
# 檔尾「判定支持所需的可用真人證據」尚未綁定自動測試；上方三則已綁定的情境未改動。

@US-003 @BR-02 @BR-04 @BR-06
Feature: 整理真人觀察與證據判定
  研究員整理真人觀察，判斷問題是否成立。

  Background:
    Given 專案已有候選問題清單
    And 研究員已確認參與者的同意或授權範圍

  @happy-path @NFR-01
  Scenario: 登錄可回查的真人證據
    When 研究員登錄一筆真人觀察
    Then 該證據可回查研究問題或任務、測試輪次、同意或授權範圍與審核人
    And 若有產品版本，證據記錄對應版本

  @happy-path
  Scenario Outline: 對候選問題做判定
    Given 候選問題 "<問題>" 已有相關真人觀察
    When 研究員判定為 "<判定>" 並填寫理由
    Then 問題的狀態顯示 "<判定>"
    And 理由被保存

    Examples:
      | 問題       | 判定     |
      | 找不到入口 | 支持     |
      | 文案誤解   | 反駁     |
      | 流程過長   | 證據不足 |

  @happy-path
  Scenario: 新增 AI 未找到的問題
    When 研究員新增一個 AI 預檢未列出的問題並附上真人觀察
    Then 該問題出現在清單中，標示為真人發現

  @sad-path
  Scenario: 沒有真人觀察不可作真人判定
    Given 某候選問題只有 AI 觀察、沒有真人觀察
    When 研究員嘗試判定為「支持」
    Then 系統提示需先連結可回查的真人觀察

  @sad-path
  Scenario Outline: 判定支持所需的可用真人證據
    Given 某候選問題連結的證據只有 "<證據>"
    When 研究員判定為「支持」並寫下理由
    Then 這次判定 "<結果>"

    Examples:
      | 證據             | 結果     |
      | 一筆專家問卷回覆 | 被記錄   |
      | 公開社群貼文     | 不能記錄 |
