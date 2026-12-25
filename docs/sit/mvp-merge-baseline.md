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
