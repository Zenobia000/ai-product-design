# InsightDock 前端

React 19＋Vite＋TypeScript。開發伺服器只綁本機（MVP 沒有登入）。

| 指令 | 做什麼 |
|---|---|
| `npm run dev` | 接真後端；`/api` 代轉到 `INSIGHTDOCK_API`（預設 `http://127.0.0.1:8000`） |
| `VITE_API_MOCK=1 npm run dev` | 不需要後端，用 MSW 假資料 |
| `npm test`／`npm run typecheck`／`npm run build` | 單元測試、型別、建置 |
| `npm run e2e` | 畫面與可及性檢查（MSW 假資料） |
| `npm run e2e:real` | 0→1 整條流程接真後端（假模型），`INSIGHTDOCK_API` 預設 `http://127.0.0.1:18000` |
| `npm run gen:api` | 由 `contracts/openapi.json` 產生型別 |

**接真後端時要用 `http://127.0.0.1:5173`**：後端會檢查來源，其他埠的寫入與讀取都會被擋（要改用別的埠，後端需設 `IDEA2POC_ALLOWED_ORIGINS`）。

## 0→1 的真回應假資料

`src/features/discovery/fixtures/real.json` 是假模型後端走一次流程錄下來的回應，專案 id `real-<把關點種類>` 停在那個把關點。後端回應格式改了就重錄：

```bash
python e2e-real/capture.py <空資料夾>   # 後端在 127.0.0.1:18000
python e2e-real/bundle.py <同一資料夾>  # 去掉容器路徑與工具錯誤訊息後寫入 real.json
```

手寫樣本（`features/discovery/mocks.ts`）保留給真流程不容易產生的狀態：失敗、依舊版產生、結案。
