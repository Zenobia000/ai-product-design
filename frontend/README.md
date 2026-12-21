# frontend

InsightDock demo 前端：Vite＋React＋TypeScript。架構與規則見 [`docs/12_frontend_architecture.md`](../docs/12_frontend_architecture.md)，畫面規格在 [`docs/design/`](../docs/design/)。

目前完成：骨架（路由、tokens、API client、示範帳號選單）、PLAN-1（S1 專案清單、S2 建立專案、S5 測試計畫表單、S6 查閱）、TRIA-1（T1 證據判定總覽、T2 登錄真人證據、T3 判定）、REDS-1（R1 方案入口、R2 提交方案、R3 方案詳情與核可）。

## 開發

```bash
# 後端（另一個終端機，repo 根目錄）
cd backend && .venv/Scripts/python -m uvicorn insightdock.main:app --port 8000

# 前端
cd frontend
npm install
npm run dev          # http://127.0.0.1:5173，/api 與 /demo 轉給 8000
```

## 指令

| 指令 | 用途 |
| --- | --- |
| `npm run build` | 型別檢查＋建置 |
| `npm test` | Vitest＋Testing Library＋MSW |
| `npm run e2e` | Playwright＋axe；自動起全新的後端（8010）與 dev server（5174），用本機 Chrome |
| `npm run gen:api` | 後端在 8000 時，重新產生 `src/api/schema.gen.ts` |

## 目錄

```plaintext
src/
├── app/        # 路由組合、AppShell、帳號
├── api/        # client（中介層）、errors、schema.gen.ts、manual.ts（產生器帶不出的手寫型別）
├── features/   # 一個模組一個目錄：project、plan、tria、reds
├── shared/     # 共用元件、文案、hooks
├── styles/     # tokens.css（唯一色彩來源）、base.css
└── test/       # Vitest 設定與 MSW 假後端
e2e/            # Playwright 旅程：plan-1、one-to-hundred（專案丙全程）、zero-to-one-evidence
```
