# Feature 29：頁面外框、儲存狀態與版本紀錄
# 對應 PRD：US-029｜BR-01、BR-03｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F17。延伸 US-012。
# AI 角色名稱（PRD Q-008）與 AI 面板內是否放由人按下的執行按鈕（PRD Q-007）待確認，本檔不寫這兩項的場景。

@US-029 @BR-01 @BR-03
Feature: 頁面外框、儲存狀態與版本紀錄
  團隊成員隨時知道內容是否已儲存，並可查看版本紀錄；
  外框的 AI 面板沿用 AI 管家的規則。

  Background:
    Given 團隊成員正在編輯專案中的一份文件

  @happy-path @smoke-test
  Scenario: 顯示已儲存狀態
    When 成員的修改存檔完成
    Then 外框顯示內容已儲存

  @happy-path @NFR-02
  Scenario: 查看版本紀錄
    Given 這份文件已有多個版本
    When 成員開啟版本紀錄
    Then 系統列出各版本的修改者與時間

  @happy-path
  Scenario Outline: AI 面板依工作類型提供協助
    When 成員在 "<工作類型>" 相關頁面開啟 AI 面板
    Then AI 面板提供與 "<工作類型>" 相關的建議

    Examples:
      | 工作類型 |
      | 研究     |
      | 設計     |
      | 開發     |

  @sad-path
  Scenario: AI 面板不代人記錄判定、核可或決策
    When 成員要求 AI 面板直接核可一個版本
    Then 系統不會由 AI 寫入核可紀錄
