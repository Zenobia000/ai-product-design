# Feature 28：結案交付分享與上線成效
# 對應 PRD：US-028｜BR-03、BR-07、BR-08｜NFR-01
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F16。延伸 US-006、US-011。
# PM 可停用分享連結（使用者 2026-12-21 確認，PRD D-007）。
# 遮蔽確認完成後自動恢復分享（PM 決定 2026-12-21，PRD D-008）；T106 另補 DLVR SRS §6.2 #16 的存取紀錄缺口。

@US-028 @BR-03 @BR-07 @BR-08
Feature: 結案交付分享與上線成效
  PM 用唯讀連結分享結案交付，並把上線成效接回原決策。

  Background:
    Given 專案已有核定的結案交付

  @happy-path @smoke-test
  Scenario: 產生唯讀分享連結
    When PM 產生分享連結
    Then 持有連結的人可以看到交付內容
    But 不能修改任何內容

  @sad-path @NFR-01
  Scenario: 連結只開放交付內容
    Given 有人持有分享連結
    When 他嘗試讀取專案中交付以外的內容
    Then 系統拒絕，讀到交付以外內容的次數為 0

  @sad-path @NFR-01
  Scenario: 有未遮蔽片段時暫停分享
    Given 交付中有一個片段尚未完成遮蔽審核
    When 有人開啟分享連結
    Then 系統顯示分享已暫停
    When 遮蔽確認完成
    Then 分享連結自動恢復可看，不需要 PM 再操作

  @happy-path
  Scenario: PM 停用分享連結
    When PM 停用分享連結
    Then 持有連結的人再也看不到交付內容

  @happy-path
  Scenario: 上線成效接回原決策
    When PM 錄入上線後的成效
    Then 成效連回原決策與版本

  @happy-path @NFR-01
  Scenario: 每次開啟分享連結都留存取紀錄
    When 有人開啟分享連結
    Then 系統記錄這次存取的時間與連結代碼
