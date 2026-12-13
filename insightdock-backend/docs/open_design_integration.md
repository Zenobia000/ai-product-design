# InsightDock Agent 3 串接 OpenDesign

`open_design_client.py` 將去識別化的 Markdown 或純文字易用性報告轉成設計任務，再透過 OpenDesign 產出一份可切換多個方案的 HTML 原型。預設要求 3 個方案，可指定 2 至 5 個。任務要求各方案連回報告發現，說明介面變更、取捨與驗證方式，供人工評選。

Client 只用 Python 標準函式庫，支援 Python 3.10 以上。測試使用 pytest 和 Mock HTTP，並封鎖 Socket 連線。預設關閉提交，即使程序中已有模型憑證也不會送出任務。

## Windows PowerShell 跑 Mock 測試

在 `insightdock-backend` 根目錄執行。若現有 Python 環境已安裝 pytest，可直接執行最後一行，將 `$odMockPython` 換成該環境的 Python。以下用暫存資料夾建立專用測試環境。若電腦沒有 `py` 啟動器，請改用已安裝的 Python 3.10 以上版本。

```powershell
$odMockVenv = Join-Path $env:TEMP 'insightdock-open-design-venv'
py -3 -m venv $odMockVenv
$odMockPython = Join-Path $odMockVenv 'Scripts\python.exe'
& $odMockPython -m pip install 'pytest>=8.3,<9'
& $odMockPython -B -m pytest --noconftest -p no:cacheprovider -q tests/test_open_design_client.py
```

首次安裝 pytest 需要下載套件。指令只收集這個測試檔，且跳過後端共用的測試初始化。Mock 測試可離線執行，不需要啟動後端或設定任何 API token、模型金鑰。

## Docker 跑 Mock 測試

仍在 `insightdock-backend` 根目錄執行，使用 Docker Desktop 的 Linux 容器模式。建置測試映像時會下載 Python 和 pytest。執行測試時會以唯讀方式掛載本機後端，並停用容器網路。

```powershell
@'
FROM python:3.12-slim
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
RUN python -m pip install --no-cache-dir "pytest>=8.3,<9"
'@ | docker build -t insightdock-open-design-test -
$odSource = (Get-Location).Path
docker run --rm --network none --mount "type=bind,source=$odSource,target=/app,readonly" -w /app insightdock-open-design-test python -B -m pytest --noconftest -p no:cacheprovider -q tests/test_open_design_client.py
```

## 後端接線範例

目前專案的 HTTP 後端是 FastAPI。範例使用獨立的 Python client，日後確認接線位置後可放在服務層及背景工作。本次驗證只執行上方的 Mock 測試。

```python
from app.agents.open_design_client import OpenDesignClient, OpenDesignConfig

client = OpenDesignClient(OpenDesignConfig.from_env())

# report_text 是已去識別化的易用性報告。
# request_id 由後端為這次邏輯任務產生並先行保存。
accepted = client.submit_report(report_text, client_request_id=request_id)
# 儲存 accepted.run_id、accepted.client_request_id 和需要的對話識別碼。
```

```python
from pathlib import Path

# 背景工作用已保存的 run_id 續查。
status = client.get_run(run_id)                # 單次狀態查詢
result = client.wait_for_prototype(run_id)    # 完成後下載並檢查 HTML
Path("insightdock-prototype.html").write_text(result.html, encoding="utf-8")
```

| 介面 | 回傳與行為 |
| --- | --- |
| `submit_report` | 用 `POST /api/runs` 取得 HTTP 202 及 OpenDesign 的 `runId`。回傳物件也包含這次提交的 `clientRequestId`，以及 OpenDesign 提供的對話、助理訊息識別碼。 |
| `get_run` | 用 `GET /api/runs/:id` 取得 `queued`、`running`、`succeeded`、`failed` 或 `canceled`。 |
| `wait_for_prototype` | 等待 `succeeded` 且 `deliverableValid` 為 `true`，再按 `deliverableEntryFile` 透過 `GET /api/projects/:id/files/{path}` 下載。檢查專案相對路徑、HTML 類型、UTF-8、非空的 HTML 主體及 8 MiB 大小上限。 |

任務要求將各方案的樣式、程式及素材內嵌在同一份 HTML。檔案驗證涵蓋交付條件，方案數、互動可用性和是否回應報告發現仍由人工評選。正式預覽應將生成的 HTML 放在隔離的網站來源或沙盒內，避免與 InsightDock 共用登入狀態。

提交逾時或中途斷線時，OpenDesign 可能已受理。若要重試，沿用原來的 `clientRequestId` 和相同的任務內容。Client 不自動重送 POST。等候逾時只會結束這次本端等待，可用已保存的 `runId` 續查。由於輸出位於 OpenDesign 專案檔案中，並行設計任務各用獨立的專案，避免覆寫彼此的 `index.html`。

| 例外 | 後端可取得的資訊 |
| --- | --- |
| `ConfigurationError` / `SubmissionDisabled` | 環境設定未完成或提交開關關閉。 |
| `APIError` | HTTP 狀態碼 `status_code` 與可取得的 `error_code`。HTTP 401/403 可檢查 token 與專案權限。 |
| `TransportError` / `RequestTimeout` | HTTP 連線錯誤或單次請求逾時。提交失敗時可用 `client_request_id` 查對原任務。 |
| `PollTimeout` | `run_id` 和最後一次取得的 `last_status`。輪詢中的暫時性連線錯誤及 HTTP 408、429、500、502、503、504 會在等候期限內重試。 |
| `RunTerminated` | `run_id`、`status`（`failed` 或 `canceled`）和可取得的 `error_code`。 |
| `ProtocolError` / `InvalidPrototype` | API 回覆格式異常，或原型檔案缺失、無法驗證。 |

每次 HTTP 請求有自己的網路逾時。輪詢用單調時鐘控制整體等候，並把後續請求和等待間隔限制在剩餘時間內。標準函式庫的網路逾時適用於阻塞 I/O，極慢的分段回應或 DNS 可能使單次呼叫晚於期限才返回。

## 環境變數

`OpenDesignConfig.from_env()` 讀取目前程序的環境。以下是 client 設定，daemon 的 Docker Compose 設定另見下一節。

| 名稱 | 用途與預設值 |
| --- | --- |
| `OD_BASE_URL` | OpenDesign daemon 位址，預設 `http://127.0.0.1:7456`。 |
| `OD_PROJECT_ID` | 已存在且已授權的 OpenDesign 專案 ID，必填。 |
| `OD_API_TOKEN` | 如 daemon 要求驗證，設定其 token，client 會以 Bearer header 傳送。 |
| `OD_WORKSPACE_ID`、`OD_WORKSPACE_MEMBER_ID` | Team 專案使用呼叫者獲授權的兩個識別碼，需一起設定。Personal 專案可省略。 |
| `OD_AGENT_ID` | 提交時必填，使用 daemon 已安裝的 Agent ID，例如 `opencode`。查詢既有任務時可省略。 |
| `OD_MODEL` | CLI Agent 可省略並沿用該 CLI 的設定。BYOK 要填明確的模型 ID。 |
| `OD_REQUEST_TIMEOUT_SECONDS` | 單次網路請求逾時，預設 10 秒。 |
| `OD_POLL_TIMEOUT_SECONDS` | 等到原型驗證完成的期限，預設 120 秒。 |
| `OD_POLL_INTERVAL_SECONDS` | 輪詢間隔，預設 2 秒。 |
| `OD_ALLOW_SUBMISSION` | 預設 `0`。正式提交經授權後，才在執行任務的程序設為 `1`。此開關只控制 POST 提交。 |

日後若選用 `OD_AGENT_ID=byok-opencode`，daemon 環境需有 OpenCode 執行檔。Client 每次提交會附上 `byokProvider`：

- `OD_BYOK_PROTOCOL` 填入 OpenDesign 支援的供應商協定，`OD_BYOK_BASE_URL` 填 API 根路徑。Azure 必填 URL，可另用 `OD_BYOK_API_VERSION`。
- `OD_BYOK_API_KEY` 是供應商憑證，與 daemon token 分開。對方確定接受無金鑰呼叫時，設 `OD_BYOK_REQUIRES_API_KEY=0` 並留空金鑰。
- 本次測試使用虛構的 BYOK 設定。Python 程式的 HTTP 請求以 OpenDesign 為目的地，由 OpenDesign 負責模型執行。

## OpenDesign Docker 啟動與唯讀連線檢查

啟動 daemon、查健康狀態和列出專案都不會提交模型任務。如果已有 daemon，可直接執行唯讀檢查。

在獨立資料夾取得官方專案，再進入 `deploy`。從範本建立 `.env`，填入安全的 `OD_API_TOKEN`。如果已有 `.env`，沿用既有檔案與 token。

```powershell
git clone --depth 1 https://github.com/nexu-io/open-design.git open-design-daemon
Set-Location .\open-design-daemon\deploy
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
notepad .env
# 存檔後執行
docker compose pull
docker compose up -d --no-build
docker compose ps
```

Windows 主機使用官方 Compose 預設的 `http://127.0.0.1:7456`。以下會提示輸入 daemon token，再列出 Personal 專案。若需要新專案，可先在 OpenDesign 中建立空專案。

```powershell
$env:OD_BASE_URL = 'http://127.0.0.1:7456'
$odTokenInput = Read-Host 'OpenDesign daemon token' -AsSecureString
$env:OD_API_TOKEN = [System.Net.NetworkCredential]::new('', $odTokenInput).Password
$odHeaders = @{ Authorization = "Bearer $env:OD_API_TOKEN" }
Invoke-RestMethod "$env:OD_BASE_URL/api/health" -Headers $odHeaders
(Invoke-RestMethod "$env:OD_BASE_URL/api/projects" -Headers $odHeaders).projects |
    Select-Object id, name
$env:OD_PROJECT_ID = Read-Host 'OpenDesign project ID'
$env:OD_ALLOW_SUBMISSION = '0'
```

如果 InsightDock 後端也在 Docker 內，讓它加入 daemon 的 Docker 網路並使用服務名稱。官方未改名的 Compose 網路為 `open-design_default`，容器內的 `OD_BASE_URL` 用 `http://open-design:7456`。若要查詢既有任務，回到 `insightdock-backend` 根目錄，並準備屬於該專案的 `runId`。

```powershell
$odBackendDir = (Get-Location).Path
$env:OD_RUN_ID = Read-Host 'Existing OpenDesign run ID'
@'
import os
from app.agents.open_design_client import OpenDesignClient, OpenDesignConfig

client = OpenDesignClient(OpenDesignConfig.from_env())
print(client.get_run(os.environ["OD_RUN_ID"]))
'@ | docker run --rm -i --network open-design_default `
  -e OD_BASE_URL=http://open-design:7456 -e OD_PROJECT_ID -e OD_API_TOKEN -e OD_RUN_ID `
  --mount "type=bind,source=$odBackendDir,target=/app,readonly" -w /app `
  insightdock-open-design-test python -B -
```

實際接線前，請在 daemon 容器內確認所選 Agent 的執行檔及認證。例如可用 `docker compose exec -T open-design sh -lc 'command -v opencode || command -v opencode-cli'` 確認 OpenCode。官方映像未附若干常見 CLI，Windows 主機安裝的執行檔也不能直接在 Linux 容器內執行。部署方式參考下方官方指引。

## 正式後端待確認

- **報告介面**　現有 Agent 3 在 `app/agents/agent_3_report_generator.py` 產生報告草稿。待確認哪個審核步驟完成後才送出設計任務，以及哪些核准欄位用來組成去識別化的 Markdown 或純文字。
- **任務儲存**　背景工作機制、任務與報告 ID 的對應，以及 `clientRequestId`、`runId` 的保存及重試方式。
- **OpenDesign 部署**　實際版本、Personal 或 Team 專案授權、Agent runtime，以及背景工作可連線的 daemon 位址。
- **交付與評選**　HTML 儲存位置、權限及隔離預覽方式，以及人工選定方案後要如何回寫。

整合範例保留為服務層呼叫，任務資料及識別碼須由正式後端提供。

## 規格來源

- [OpenDesign Headless REST API](https://github.com/nexu-io/open-design/blob/main/docs/headless-byok.md) 與 [Run 生命週期](https://github.com/nexu-io/open-design/blob/main/specs/current/run.md)。
- [Run 狀態路由](https://github.com/nexu-io/open-design/blob/38e2182c06dc24eb22c7485c8713142132c830d9/apps/daemon/src/routes/runs.ts#L3214) 與 [專案檔案下載路由](https://github.com/nexu-io/open-design/blob/38e2182c06dc24eb22c7485c8713142132c830d9/apps/daemon/src/routes/project/index.ts#L7751)。
- [OpenDesign Docker 部署](https://github.com/nexu-io/open-design/blob/main/deploy/README.md)。
- [11 月 29 日 Sunny DC 指導紀錄](https://app.notion.com/p/428886b48c6b80e7b24ed2bdd58db005)。
