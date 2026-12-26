# 一個指令開整套

需要 Docker Desktop（Docker Engine 28 以上），可用記憶體 4.5 GB 以上。在 repo 根目錄執行。第一次要建映像、下載套件，會比較久。

## 示範模式（預設）

假 AI，不需要金鑰、不花錢，0→1 與 1→100 都走得完。

```bash
docker compose up -d --build     # 開；結束時沒有錯誤就是好了 → http://127.0.0.1:8480
docker compose down              # 關，資料保留，下次接著用
docker compose down -v           # 關，而且刪除所有資料（不能復原）
```

- 1→100 可以上傳 `_import/idea2poc/scripts/link/book-site` 壓成的 zip。
- 假 AI 只會操作內附的示範內容（「書換書」原型與這個示範網站）；別的題目請用真的 AI。
- 埠被佔用時：設 `APP_PORT`、`PREVIEW_PORT` 再開（預設 8480、4480），關閉時不用設。

## 真的 AI（會花錢）

三個值都要有，缺一個就不啟動。金鑰只放在目前的終端機，不要寫進 repo。

下面是 PowerShell，分三段做，不要整段一起貼。

**一、輸入金鑰。** 第一行要單獨執行，貼上金鑰、按 Enter 之後，才執行第二行：

```powershell
$s = Read-Host "金鑰" -AsSecureString
```

```powershell
$env:ANTHROPIC_API_KEY = [Net.NetworkCredential]::new("", $s).Password
```

畫面只會顯示星號。只出現一個星號時，代表沒有貼成功，改用滑鼠右鍵貼上。

**二、開啟。** 兩個上限可以改：

```powershell
$env:IDEA2POC_BUDGET_USD = "1.2"      # 0→1 每個專案的上限（美元）
$env:UXT_RUN_BUDGET_USD = "0.8"       # 1→100 每輪內測的上限（判定結果最多再多兩成）
docker compose -f compose.yaml -f compose.real.yaml up -d --build
Remove-Item Env:ANTHROPIC_API_KEY; Remove-Variable s      # 容器裡已經有了，終端機不用留
```

**三、用完再關閉。** 不需要上面那三個值：

```powershell
docker compose -p insightdock-app-real down
```

Git Bash：第一段改成單獨執行 `read -rs ANTHROPIC_API_KEY`，再 `export ANTHROPIC_API_KEY`；第二段的 `$env:名稱 = "值"` 改成 `export 名稱=值`，開好後 `unset ANTHROPIC_API_KEY`；第三段相同。

- **用一把專門的金鑰**，在 Anthropic 主控台給它設低額度，測完就撤銷。上面兩個上限只管產品自己的用量，金鑰外流時擋不住別人用。
- **只打 `docker compose down` 關不掉真的 AI**，那是關示範模式。要用上面帶 `-p insightdock-app-real` 的指令，再用 `docker compose ls` 確認清單裡沒有它。
- 資料和示範模式分開（`insightdock-app-real_*`），兩種模式不能同時開，先關掉一個。
- `docker compose config` 與 `docker inspect` 會顯示金鑰，不要貼給別人。
- 關閉前先在畫面上停止進行中的工作：中斷的請求已經花錢，帳不一定記得到。

## 開不起來時

真的 AI 啟動失敗時，**帶著金鑰的後端可能還在執行**：看完紀錄後先執行 `docker compose -p insightdock-app-real down`，再重試。下面的指令看真的 AI 時都要加 `-p insightdock-app-real`。

看 `docker compose ps -a` 哪個服務不是 healthy，再看它的紀錄：`docker compose logs backend`、`docker inspect --format "{{json .State.Health}}" <容器>`。

### 網段衝突

出現 `Pool overlaps with other one on this address space`，或公司網路、VPN 剛好用到 `172.29.90`～`172.29.92`：

1. 先關掉（示範 `docker compose down`；真的 AI 用 `-p insightdock-app-real`）。示範與真的 AI 用同一組網段，另一種還開著也會出現這個錯誤。
2. 在 `compose.yaml` 把所有 `172.29.9` 一次換成沒有人用的，例如 `172.31.9`。位址只寫在這個檔案，但有很多處（後端與預覽的位址、執行器的檢查清單、最下面的網段），要全部一起換；漏掉的話，後端開不起來或隔離檢查不會過。
3. 執行 `docker compose config -q` 確認格式，再重新開。

## 服務與網路

| 服務 | 網路 | 本機埠 | 拿得到的東西 |
|---|---|---|---|
| frontend（nginx） | front、web | 127.0.0.1:8480（網頁與 `/api`）、127.0.0.1:4480（產品預覽） | 靜態檔 |
| backend | web（API 8000）、link（AI 步驟 8001）；真的 AI 時多一個 out | 無 | 資料、token、金鑰 |
| preview | 和 backend 共用 | 無 | 資料；沒有金鑰與 token |
| tester（執行器） | link | 無 | 自己的資料、token；沒有金鑰 |
| tokens | 無 | 無 | 跑一次就結束，產生兩個 token |

- `web`、`link` 沒有對外出口，也沒有宿主的閘道位址。示範模式只有 frontend 接得到一般網路；真的 AI 時 backend 多一個出口，preview 因為共用網路也有。
- 執行器完全不連公開網路：受測網站的外部字型、圖片與程式檔都載不到。
- 改啟動設定後跑 `python -m pytest deploy/test_compose.py`（只讀設定，不開容器）。
- 執行器的健康檢查（`deploy/isolation.mjs`）每分鐘實際連一次：API、前端、產品預覽、宿主與公開網路都要連不到，只有 `backend:8001`、`backend:4174` 連得到；對方「拒絕連線」也算不對，因為代表網路是通的；多接任何一個網路也算不對。啟動時不對，前端就不會開；開好之後才變成不對，只會顯示 unhealthy，不會自動關閉。
- 真的 AI 時，後端自己也會檢查內測埠的隔離（契約 §3.4.1）。preview 等的是「backend 容器已開」、不是「已健康」，後端等的是預覽的埠，所以不會互等。執行器等後端健康才開，前端等執行器健康才開。
- 要重開後端用 `docker compose restart backend`，preview 會一起重開。單獨 `docker restart` 後端會讓 preview 失去網路。
- token 第一次啟動時產生，放在 `tokens` volume；要換就先關掉再 `docker volume rm insightdock-app_tokens`。

## 改程式位置

只改 `compose.yaml` 最上面的 `x-paths`。`*_DIR` 是在 repo 的位置，`*_PATH` 是在後端映像裡的位置；Dockerfile 沒有預設值。

## 版本固定

- 基底映像都有 digest；Python 照 `requirements.lock`，原型建置套件照 `template-lock.json`，其餘照各資料夾的 `package-lock.json`。apt 套件沒有固定版本。
- `backend/pyproject.toml` 或 `poc-runtime/template/package.json` 改了相依套件時，兩個 lock 要一起更新。

## 已知限制

- 建置原型（`vite build`）和後端是同一個使用者，讀得到資料與後端程序的環境變數，真的 AI 時包含金鑰。
- 正在內測的版本，被攻破的執行器讀得到；同時測兩個專案時兩個都看得到。
