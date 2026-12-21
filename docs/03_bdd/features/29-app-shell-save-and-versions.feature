# Feature 29：頁面外框、儲存狀態與版本紀錄
# 對應 PRD：US-029｜BR-01、BR-03｜NFR-02
# 索引與標籤約定：../../03_behavior_driven_development_guide.md
# 範圍擴大（使用者 2026-12-21，PRD D-005）；PRD §3.3 F17。延伸 US-012。
# AI 角色名照設計稿，名稱後加「（AI）」（PRD Q-008 已決，使用者 2026-12-21）；AI 面板可放由人按下的決策按鈕，須二次確認、記錄者是人（PRD Q-007 已決）。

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
  Scenario Outline: AI 面板依工作類型提供協助並顯示角色名
    When 成員在 "<工作類型>" 相關頁面開啟 AI 面板
    Then AI 面板以 "<角色名>" 的名稱出現
    And 提供與 "<工作類型>" 相關的建議

    Examples:
      | 工作類型 | 角色名         |
      | 研究     | 研究大師（AI） |
      | 設計     | 設計大師（AI） |
      | 開發     | 開發大師（AI） |

  @sad-path
  Scenario: AI 面板不代人記錄判定、核可或決策
    When 成員要求 AI 面板直接核可一個版本
    Then 系統不會由 AI 寫入核可紀錄

  @happy-path @NFR-02
  Scenario Outline: 面板的決策按鈕須二次確認，記錄者是人
    Given AI 面板顯示 "<按鈕>" 按鈕
    When 成員按下該按鈕
    Then 系統先顯示二次確認，列出依據與還沒驗證的事
    When 成員確認
    Then 該決定被記錄，記錄者是按下按鈕的成員

    Examples:
      | 按鈕       |
      | 採納       |
      | 確認並送出 |
      | 開始內測   |
      | 採納改版   |

  @sad-path @NFR-02
  Scenario: 儲存失敗時保留輸入並可重試
    Given 成員修改了文件內容
    When 存檔失敗
    Then 外框顯示儲存失敗與原因，並提供重試
    And 成員剛輸入的內容沒有遺失

  @happy-path
  Scenario: AI 修改的版本在版本紀錄中標示確認者
    Given 文件有一個版本是成員確認 AI 建議後存成的
    When 成員開啟版本紀錄
    Then 該版本標示為 AI 建議，並顯示確認的成員
