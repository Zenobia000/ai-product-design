# MVP 融合：搬移前的測試基準

- 日期：2026-12-25。對象是**未修改**的來源快照，用來判斷之後的失敗是不是融合造成的。
- 全部為離線測試（`LLM_MOCK=1` 或本機假 Claude）。**沒有呼叫真實模型，不能用來說明 AI 品質。**

## 0→1（`Luke19990919/Final-Project@8686538`）

環境：Linux 容器（Playwright 1.66.0 映像、Python 3.12.3、Node 22.24.0），`uv sync --frozen`。不含 `slow` 標記。

| 範圍 | 結果 |
|---|---|
| `backend/tests` | 264 passed |
| `agents/common/tests` | 24 passed |
| `agents/uiux/tests` | 984 passed |
| `agents/dev/tests`（分三份） | 422 passed、**3 failed**、1 skipped |

已知失敗（來源 repo 的 CI 也是同樣三項）：

- `test_chat_image_and_dock.py::Page::test_browser_voice_fallback_names_the_reason`
- `test_chat_image_and_dock.py::LongReply::test_long_reply_goes_out_in_pieces_and_every_piece_fits_the_server`
- `test_export.py::Export::test_ai_and_voice_say_honestly_that_the_offline_file_cannot_do_it`

原因：測試預期瀏覽器有系統語音；Linux 沒有，朗讀回 `synthesis-failed`，畫面改顯示另一句說明。待辦：測試改用假的 `speechSynthesis`。

## 1→100（`Zenogu/product_hatcher@5fd33fa`）

環境：Windows 11、Node 26.15.1，`npm run check`。

| 範圍 | 結果 |
|---|---|
| 型別、契約、建置 | 通過 |
| `test:code` | 662 passed、2 failed（逾時） |
| `test:browser` | 233 passed |
| `test:e2e` | 164 passed |

兩項逾時都在 `tests/integration/export/export.test.ts`（15 秒上限，當時同時在建容器）；單獨重跑該檔 21 passed。

## 未解問題

### `test_triage.py::test_fix_then_acceptance_reject_loop_still_capped` 偶發失敗（原因未證實）

- **現象**：2026-12-25 在 `mvp/upload-zip` 的 `62c1b17` 跑完整 `backend/tests` 時失敗 1 次。最後一次 `decision?wait=true` 返回時，`pending_checkpoint` 是 `None`，代表專案不在等待狀態。
- **可重現相同錯誤的條件**：把 `WAIT_TIMEOUT` 從 30 秒改成 2 秒。這時請求先返回，專案仍是 `running`。
- **不支持「只是逾時」的證據**：失敗那次整個測試不到 36.2 秒，30 秒的等待要幾乎占滿才說得通。CPU 限到 0.1 顆時，這一步只等 4 秒；歷次量到最長 12.3 秒。
- **沒有重現**：單獨重跑、加壓重複 14 次、完整套件 1 次都通過，沒有出現 `failed`。
- **尚未證實**：當時專案是 `running` 還是 `failed`。如果是 `running`，也可能是流程卡住或漏掉喚醒，不只是慢。該分支沒有改流程控制，判斷與它無關，但這是推論。
- **下次發生時**：測試會印出 `status`、`stage`、`round`、`error`、`failure` 與最後 6 個任務。依專案狀態判斷，不要只重跑到通過就結案。
