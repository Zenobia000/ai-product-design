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

目前只有記憶體實作（`platform/memory`）；PostgreSQL（`platform/db`）、任務表（`platform/jobs`）、
LiteLLM（`platform/llm`）、Playwright（`platform/browser`）待環境就緒後落地。
