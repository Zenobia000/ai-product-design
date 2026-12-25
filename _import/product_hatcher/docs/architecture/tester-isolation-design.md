# 執行器的身分驗證、連線限制與瀏覽器隔離

狀態（2026-12-25）：**A、B 已實作，待獨立稽核與核准合併；C1 由 PM 寫在 compose，尚未完成；C2 只有設定檔草案，沒有接上；C4 不做。** 對應融合契約 §3、§3.4。

A、B 合併，並依 C 分開網路之前，不可把 `UXT_HOST=0.0.0.0` 接上有後端的網路。

## 要防什麼

受測網頁是別人寫的程式，會在執行器裡的 Chromium 執行。要確保三件事：

1. 同網路的其他容器不能隨意操作執行器。
2. 受測網頁連不到 backend、前端、其他版本與執行器自己。
3. 就算 Chromium 被攻破，拿到的東西也不足以操作 backend。

## A. 身分驗證

| 項目 | 做法 |
|---|---|
| 設定 | 兩個方向各一個：`UXT_INTERNAL_TOKEN`（backend 呼叫執行器）、`UXT_BACKEND_TOKEN`（執行器呼叫 backend）。各至少 32 個字元且不可相同，否則拒絕啟動，本機開發也一樣 |
| 檢查 | 每個請求都要帶 `X-Internal-Token`，用固定時間比對。放在最前面的 hook，先於讀取內容與路由，不合格一律回 401 `unauthorized` |
| 例外 | 只有 `GET /health`，只回 `{"ok":true}` |
| 瀏覽器來的請求 | `/internal/*` 帶 `Origin` 就拒絕，和 backend 相同；`/api/v1` 保留原本的 `Origin` 檢查。Host 檢查保留 |
| 舊 API | `/api/v1` 在 D 線移除；移除前同樣要 token。舊操作介面不會帶 token，所以會失效 |
| 不外流 | token 不進日誌、錯誤、事件或結果 |

啟動 Chromium 時**只傳列出的環境變數**（`browser/env.ts`：`PATH`、`HOME`、語言、暫存資料夾等；Windows 另加系統必要的幾個）。原本只拿掉 `ANTHROPIC_API_KEY`，其他都會傳進去。

## B. 只允許連受測版本

**預設全部拒絕，只放行清單。** 有兩層：

1. `gate.ts`（SOCKS 轉接）：Chromium 的所有連線都從這裡出去，只看得到主機與埠。不在清單、也沒有被第 2 層核准的一律拒絕。
2. `session.ts` 的「送出請求前詢問」：看得到方法與種類，決定公開網路的哪些請求可以核准。核准只對那個主機與埠有效 30 秒。

| 連線對象 | 處理 |
|---|---|
| `target.allowedOrigins` 的主機名稱＋埠，完全相符 | 放行 |
| 上面以外的內部主機名稱、私有位址、本機、link-local（含雲端 metadata 169.254.169.254） | 拒絕 |
| 公開網際網路，80 與 443 埠 | 只放行圖片、樣式、字型與程式檔的 GET、HEAD；`UXT_PUBLIC_ASSETS=0` 時全部拒絕 |
| 公開網際網路的其他請求：整頁換頁、iframe、表單、`fetch`／XHR、`sendBeacon`、影音、WebSocket、其他埠 | 拒絕 |
| link-local 與雲端 metadata | 永遠拒絕，即使列在 `allowedOrigins` |
| 執行器自己的埠 | 永遠拒絕，即使列在 `allowedOrigins` |

細節：

- **UDP 與 DNS 不經過 SOCKS 轉接，要在瀏覽器關掉。** `--webrtc-ip-handling-policy=disable_non_proxied_udp` 讓 WebRTC 不送 UDP；`--host-resolver-rules` 讓 Chromium 完全不自己查 DNS，網域一律由轉接解析。否則網頁可用 STUN 直接送資料到任何位址，或把資料放在主機名稱裡用 DNS 查詢送出去。這兩種連線不經過轉接，所以**擋下時不會出現在 `blockedConnections`**。
- **先統一寫法再比對。** 主機名稱轉小寫、去掉結尾的點；IP 先轉成位元組再判斷，涵蓋 `::ffff:10.0.0.1`、`::ffff:a00:1`、展開的 IPv6、NAT64（`64:ff9b::/96`）與 6to4。私有範圍用 `node:net` 的 `BlockList`，不再用正則。
- **DNS 改指向。** 在連線當下解析，並只連到剛檢查過的那些位址。
  - 不是受測版本的網域：任何一個位址屬於內部就拒絕。
  - 受測版本的網域：同時回公開與內部位址就拒絕；第一次是公開、後來變成內部也拒絕。第一次的結果保留到瀏覽器關閉，換任務不清除；換人設會開新的瀏覽器，重新判斷。
  - 受測版本的網域從一開始就**只**解析到內部位址：會放行，因為預覽主機本來就在內部網路。這一層分不出它是預覽主機，還是故意指向內部的外部網域。
- **`/internal` 只測我們自己的預覽主機。** 請求的 `target.network` 必須是 `preview`；`external` 或漏送都回 `validation_failed`。因為上一點，受測主機只收 `127.0.0.1`、`localhost`、`*.localhost` 與 `UXT_TARGET_HOSTS` 列出的名稱，其餘（含所有外部網址）一律回 `validation_failed`。`allowedOrigins` 只能有一個，而且必須是 `startUrl` 的來源。`external` 這個值已在契約裡，但首版還不支援；日後要開放時，外部目標解析到內部必須拒絕。
- **`<專案>-v<N>.localhost` 在容器裡會解析到自己。** 另設 `UXT_PREVIEW_UPSTREAM`（例如 `preview:4174`）：只有放行清單裡的 `*.localhost` 才轉到那裡。這個對應只由部署設定，請求不能指定。
- **同一台預覽伺服器上的其他版本**主機名稱不同，不在清單內，所以連不到。
- **`pathPrefix` 不能在這一層做**，因為 HTTPS 連線看不到路徑。改在第 2 層檢查，只限制整頁換頁；圖片、樣式等子資源不受路徑限制。`#` 後面的內容不參與比對。
- 被擋的連線寫進該次嘗試的 `blockedConnections`（主機、埠、原因、次數、資源類型、發生在哪些操作期間；不記路徑），最多 20 個位置（主機、埠與原因），同一主機最多 3 個，每個位置最多 5 筆：圖片、最先出現的 3 種類型，其餘併入 `other`。這樣一個主機用再多類型，或試再多埠，也擠不掉別的主機。7 個主機各用 3 個埠就能佔滿，所以有位置沒列出時，`blockedConnectionsTruncated` 會是 true；沒列出的一樣連不到，報告才分得出「網站壞了」與「被我們擋掉」。不提供給扮演人設的 AI。原因只依主機名稱的字面判斷，解析後才發現是內部的除外；不會為了被擋的網域去查 DNS。
- Chromium 自己會連 Google：查詢表單自動填入（`content-autofill.googleapis.com:443`），以及在輸入框打字時下載拼字字典（`redirector.gvt1.com:443`，只在 Linux 出現）。兩者都連不出去；和受測網頁無關，所以不列入紀錄。網頁用 `fetch`、圖片、表單或一般 WebSocket 連這兩個主機仍會記錄。實測有四種方式不會記錄，因為這一層分不出它們和瀏覽器自己的連線：worker 與 service worker 的 WebSocket，以及 WebRTC 走 TCP 或 TLS 的 TURN。`preconnect` 與 `dns-prefetch` 實測沒有產生連線。

### 公開網路：使用者決定（2026-12-25）

受測網頁可以讀取公開網路的字型、圖片、樣式和程式檔，**預設開啟**，保留設定可切換成完全不連。完全不連時，用 Google Fonts 或 CDN 樣式的網站會破版，AI 會把破版報成網站問題。

**放行的 GET 網址仍可能夾帶網頁看得到的內容。測真實資料時，要設定 `UXT_PUBLIC_ASSETS=0`。**

### 已知限制

- **核准後 30 秒內的其他 TCP 連線**：核准只認主機與埠，看不到用途。網頁先向某個公開主機讀過圖片，30 秒內就能對**同一主機、同一埠**另開連線：worker 與 service worker 的 WebSocket，以及網頁用 WebRTC 走 TCP 或 TLS 的 TURN（稽核指出，這裡沒有自動測試）。沒有核准過的主機、內部服務都連不到。能洩漏的內容和圖片網址相同。MVP 用假資料，可以接受；**用真實資料前，必須設 `UXT_PUBLIC_ASSETS=0`，或在 worker 層擋掉。**
- 網頁自己的 WebSocket 被擋時，網頁只收到「關閉」，不會收到「錯誤」。
- 受測網站的 API 在另一個來源時，首版不支援（契約只放一個來源），會被擋下並記錄。

### 會受影響的情況

- 直接測公司內網或本機網址：預設會被拒絕，必須是 `target` 指定的那一個。
- 公開網站使用 80、443 以外的埠：該資源會被擋下並記錄。

### 驗收測試

`tests/integration/browser/isolation.test.ts`：用真 Chromium 開惡意測試頁，旁邊放一台假 backend，並記錄出口實際連了哪些位址。

- 對照組先確認：放行時，21 種方法都真的連得到。涵蓋網頁、worker、service worker 裡的 `fetch`（GET、POST）、WebSocket、EventSource，以及 `img`、`script`、樣式、iframe、影音、`object`、表單、`sendBeacon`、302 轉址。
- 不放行時，假 backend 的連線數為 0。另外也試了整頁換頁、彈出視窗與 `<link rel=preconnect>` 等預先連線，目標包含 IPv6 寫法、內部主機名稱、解析到內部與 metadata 位址的網域。
- 公開網路用假的公開網域測，不真的上網；只有圖片、樣式與程式檔的 GET 收得到。
- 受測網站自己的圖片、POST 與 WebSocket 照常。

`tests/integration/browser/leak.test.ts`：不經過轉接的連線，由真的 UDP 接收端與 DNS 伺服器確認收到 0 筆。網頁會試 STUN、TURN（UDP、TCP、TLS）、直接指定的 ICE 位址，以及 `dns-prefetch`。對照組用原本的旗標，確認接收端收得到 UDP，以及 STUN 主機名稱的 DNS 查詢。**`dns-prefetch` 在對照組也收不到（稽核實測），所以這一項沒有證明力**，只是留著以防日後 Chromium 改變行為。

DNS 的部分只在 Linux 容器、而且系統 DNS 指向容器自己時才檢查，要加 `docker run --dns 127.0.0.1`；其他環境會顯示「略過」與原因，只檢查 UDP。自動測試環境（設了 `CI`）少了這個設定會直接失敗。

## C. 瀏覽器隔離

現況實測（2026-12-25，`mvp-tester` 映像）：

| 容器設定 | 沙箱關（現況） | 沙箱開 |
|---|---|---|
| Docker 預設 | 可啟動；網頁程序和服務在同一個 PID namespace | **無法啟動** |
| `seccomp=unconfined` | 同上 | 可啟動；網頁程序在自己的 user 與 PID namespace |

| 方案 | 效果 | 代價 |
|---|---|---|
| C1. 分開網路 | 就算瀏覽器被攻破，也只碰得到執行器所在的網路 | 只改 compose |
| C2. 開啟 Chromium 沙箱 | 網頁程序看不到服務的 `/proc`，讀不到 token | 要附一份只多開放 user namespace 的 seccomp 設定檔，不用 `unconfined`；主機若停用 user namespace 就無法啟動 |
| C3. 瀏覽器用另一個使用者 | 讀不到服務的環境變數與檔案 | 服務目前不是 root，不能切換使用者，要改啟動方式；強制關閉瀏覽器的程式也要改 |
| C4. 瀏覽器放獨立容器 | 隔離最完整，該容器沒有任何機密 | 啟動、當掉偵測、強制關閉都要重寫，工作量最大 |

決定：**先做 C1，接著 C2**；C4 不做；做了 C2 就不需要 C3。

### C2 設定檔草案

[seccomp-chromium.draft.json](seccomp-chromium.draft.json)，**尚未接上任何 compose 或啟動方式**。內容是 Docker 官方預設規則（[moby/profiles](https://github.com/moby/profiles)，Apache-2.0，2026-12-25 下載）再加三條：

| 多開放的 | 為什麼 |
|---|---|
| `clone`、`unshare`，只限建立 user namespace | 沙箱的第一步 |
| `clone`，只限建立 PID namespace | 少了它，Chromium **不會報錯，而是卡住並吃滿一顆 CPU** |
| `chroot` | 只有容器設 `cap_drop: ALL` 時才需要 |

實測（Docker 29.10.2，WSL2 核心 6.18）：用這份設定檔，加上 `cap_drop: ALL` 與 `no-new-privileges`，沙箱可以啟動，網頁程序在自己的 user 與 PID namespace。只驗證了啟動與開一頁，沒有跑過完整測試。

接上前還要做：`session.ts` 啟動時打開 `chromiumSandbox`；在正式主機的核心上重測（有些 Linux 發行版另外限制 user namespace）；啟動時檢查沙箱真的有開，避免卡住。代價是網頁程序能碰到的核心功能變多，所以主機核心要保持更新。

### C1 的限制

執行器必須連得到 backend 才能問 AI，所以在 C2 完成前，被攻破的瀏覽器仍可能讀到 token 並連到 backend 的 `/internal/*`。因此 backend 端也要限制：這個 token 只能用在 `/internal/agent-steps/*`，不能讀寫專案資料；backend 呼叫執行器則用**另一個** token。

```text
control 網路：backend ↔ tester
site 網路：   tester ↔ preview（受測版本）
```

前端不接這兩個網路；資料庫檔案只掛在 backend。

**`UXT_BACKEND_TOKEN` 外流時的已知限制**（PM 2026-12-26 同意接受。同日實測過；標「未實測」的是讀程式推得）：

- **能弄壞正在跑的那一輪。** 攻擊者搶在執行器前面送假的下一回合，backend 會先收下；執行器接著送真的，就得到 `turn_conflict`。連續 3 個任務這樣，那一輪就以「連續 3 個任務發生執行錯誤」結束。之後新的一輪正常。
- **能拖住正在跑的那一輪。** backend 同時只處理 3 個請求，其餘排隊，最多等 60 秒。3 條不送完的連線佔住名額時，正常請求實測等約 30 秒；連線更多時，等 60 秒後失敗。公開 API 不受影響：50 條各 75 MB 不送完時，仍全部成功。
- **也能送假的畫面與操作紀錄**（未實測），讓那一輪的判定不可信。backend 只能核對人設、任務與次數，不能分辨畫面真假。
- **花費仍有上限。** 每次呼叫模型前都檢查，最多是這一輪的上限，加 20% 給判定，再加一次呼叫的費用。上限 1 美元時，80 條平行請求最多花到 1.26 美元（每次 0.07 美元，用模擬的 AI）。
- **不能做的：** 編造人設、任務或多餘的嘗試；在暫停、結案或停止（停止未實測）後繼續花錢；用這個 token 呼叫公開 API。

backend 做的檢查列在合併契約 `docs/06_api/MVP-merge-contract.md` 的「執行器說的話只當成請求」。C2 完成後，網頁程序讀不到 token，這個風險才會明顯降低。

## 升級執行器

1. 先結束所有執行中與暫停中的輪次（跑完，或按停止）。
2. 再更新執行器。

2026-12-26 起請求多了必填的 `target.network`，舊版存下的 `test-run.json` 沒有這一欄，新版因此整份讀不進來。用升級前的資料複本實測：

- **已完成的輪次：** 啟動時每一輪記一次 `run recovery failed`（`StorageDataError`），向執行器查詢也會失敗。畫面上的報告與截圖存在 backend，不受影響。
- **暫停中的輪次：** 查詢、續跑與停止都會失敗，所以一定要先結束再升級。試用環境的 `upgrade.sh` 會檢查；手動更新時要自己確認。

## 還沒完成

| 對象 | 事項 |
|---|---|
| PM | C1 的 compose；完成後在真實網路上再跑一次驗收測試 |
| C 線 | 預覽伺服器只接 `site` 網路，且不和 backend 同一個程序 |
| 執行器（D 線） | 用真實資料前：worker 在圖片核准後 30 秒內，能對同一公開主機、同一埠開 WebSocket（見「已知限制」）。設 `UXT_PUBLIC_ASSETS=0`，或在 worker 層擋掉 |
| 執行器（D 線） | 被擋清單：替 `internal_address` 保留幾個位置，讓外部主機擠不掉它。同一個內部主機目前也只看得到前 3 個埠 |
| 執行器（D 線） | 執行器中途當掉時，那次嘗試的被擋清單會遺失，而且沒有標記 |
| 架構師 | 執行器回應太慢而逾時時，畫面說「內測執行器沒有啟動」，和實情不符；改成「執行器回應太慢」 |
| 執行器（D 線） | 讀取沒有 `target.network` 的舊紀錄時當成 `preview`（舊版只支援預覽），啟動時就不再報錯，暫停中的也能續跑。只放寬讀取；backend 送來的新請求漏了這一欄仍然拒絕 |
| 疑難排解 | 停止超過 120 秒後馬上開下一輪：舊版第一次會失敗，幾秒後就能開。新的提示文字（`run_already_active`）只看過程式，還沒重跑 |
