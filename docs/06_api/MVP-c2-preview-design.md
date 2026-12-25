# C2 做法：上傳網站的預覽與「能不能自動改」

狀態：待架構師確認。規則以 [MVP-merge-contract](MVP-merge-contract.md) §3.1、§3.4 為準，本檔只寫怎麼做。

## 檔案（都在 `_import/idea2poc/backend/`）

| 檔 | 內容 |
|---|---|
| `app/site_preview.py`（新） | 獨立程序 `python -m app.site_preview`，埠 `IDEA2POC_SITE_PORT`（預設 4174），只聽 127.0.0.1 |
| `app/routers/live.py`（新）＋`main.py` 掛載 | `GET /live/{pid}/` → 302；網址由 `pid`（查資料庫確認存在）與版本號重組 |
| `app/routers/projects.py` `list_versions` | 上傳版本填 `preview_url` |
| `app/support.py`（新） | 把一個版本壓成 zip 送 `POST /internal/files/inspect`，結果存成 artifact `source_support` |
| `run.sh` | 一起啟動 4174 |

## 預覽伺服器

- 主機名 `<pid>-v<N>.localhost:4174`；主機名對不到「專案存在且該版本資料夾存在」就 404。不讀網址裡的專案或版本。
- 只收 GET、HEAD，其餘 405；帶 `Service-Worker` 標頭的請求 403。
- 路徑只解碼一次，逐段檢查（拒絕 `..`、反斜線、`:`、NUL），`resolve()` 後須仍在該版本資料夾內，路徑上任何一層是連結就 404。
- 每個回應（含 404、405、轉址）：契約的 CSP＋`frame-ancestors <前端來源>`、`nosniff`、`Cache-Control: no-store`、`Cross-Origin-Resource-Policy: same-origin`（多加：別的版本不能用 `<script>`／`<img>` 載它的檔案），不送 ACAO。

## 開關

放行條件 7 項裡，5、6 屬 D 線、7 屬稽核，所以**預設關閉**：`IDEA2POC_SITE_PREVIEW=1` 才填 `preview_url`、`/live` 才轉址；關著時分別是 `null` 與 404。稽核通過後由使用者決定改預設。

## 「能不能自動改」

C2 提供 `support.of(pid, version) -> {editable, reason_code, reason} | None`（`None`＝還沒判斷）。上傳成功後呼叫一次；執行器連不上就維持 `None`，不擋上傳。

## 和別線的界線

- C1（人設與計畫）：不碰。
- C3（方案與改版）：只讀 `support.of()`，把它填進 `ProposalSet.editable／reason_code／reason` 與 `ProposalsIn.editable`，`not_editable` 的 409 也由 C3 回。**我不改 `routers/iteration.py` 與 stubs**，所以 `?_stub=not_editable` 假狀態由 C3 接上時拿掉。
- D：tester 端的 inspect 端點、只連受測版本、`X-Internal-Token`、compose 內的主機名稱。

## 測試

pytest：路徑穿越、連結、壞主機名、方法、標頭、開關、`/live`。
真瀏覽器（Playwright）：上傳惡意網站，分別嵌在主畫面的 iframe 與開新分頁，確認讀不到 `/api`、讀寫不到另一個專案、呼叫不到 AI、導不走也嵌不住主畫面。

## 要架構師決定

1. **inspect 端點誰寫？** 目前只有 schema，`product_hatcher` 沒有實作。建議我寫（新增一個路由，重用 `revision/inspect.ts` 的 `isFrameworkSource`、`isBundledOutput`）。若歸 D 線，我只寫呼叫端，用假實作測。
2. 「沒有入口 HTML」上傳時已擋掉，inspect 實際只會回 `framework_source`、`bundled_output`。這樣可以嗎？
3. 開關預設關閉是否同意？
