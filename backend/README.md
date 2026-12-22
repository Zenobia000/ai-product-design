# backend

FastAPI 模組化單體＋Worker（ADR-009）。結構與相依規則見 `docs/08_project_structure_guide.md`。

## 本機（無 Docker）

```bash
python -m venv .venv                      # .venv 不提交
.venv/Scripts/python -m pip install -e ".[dev]"   # Windows；Linux/macOS 用 .venv/bin/
.venv/Scripts/python -m pytest            # 單元、契約、整合（記憶體）、BDD
.venv/Scripts/lint-imports                # 相依規則
.venv/Scripts/ruff check .
.venv/Scripts/python -m uvicorn insightdock.main:app   # X-Demo-User 標頭切換帳號
```

## PostgreSQL（docker compose）

```bash
export POSTGRES_PASSWORD=...              # 自己設，不提交；範本見 .env.example
docker compose up -d --build migrate api worker   # db → migrate（alembic upgrade head）→ api、worker
curl localhost:8000/demo/accounts
```

- 設了 `DATABASE_URL` 時 api／worker 用 PostgreSQL，沒設就用記憶體（測試與無 Docker 的本機）。
- 種子：api 每次啟動冪等載入（`insightdock/seed_loader.py`）；手動重載用 `python scripts/load_seed.py`。
- 專案 id 每次建庫都不同（隨機），請用 `GET /api/v1/projects` 依名稱找。
- **PostgreSQL 契約測試**：`TEST_DATABASE_URL=postgresql://insightdock:<密碼>@localhost:5432/insightdock_test pytest`
  （伺服器用 compose 的 db；測試每次重建 `insightdock_test` 並從頭跑 migrations）。沒設時 postgres 參數會跳過。

## 模型客戶端

`configs/model-routing.yaml` 的 `model.client`：`fake`（替身，預設，測試一律用它）或 `litellm`（呼叫本機 Ollama）。
環境變數 `INSIGHTDOCK_MODEL_CLIENT`、`OLLAMA_BASE_URL` 可覆寫。用 LiteLLM 要先 `pip install -e ".[llm]"`
（Docker：`--build-arg INSTALL_LLM=1`）。真的打 Ollama 的測試：`RUN_LOCAL_MODEL=1 pytest -m local_model`。

Playwright（`platform/browser`）待環境就緒後落地。
