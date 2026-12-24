# ProdVigator UI 框架

依 `../prodvigator-daybreak_v2.pen` 產生的 React 介面框架。只有畫面與跳轉，沒有實作功能。

## 執行

Windows 可直接雙擊上一層的 `測試版UI起動.bat`。手動執行：

```
npm install      # 只需第一次
npm run dev      # 開啟終端機顯示的網址
```

## 結構

| 路徑 | 內容 |
| --- | --- |
| `src/App.tsx` | 外框：左側畫面清單、上下頁、可點處標示 |
| `src/flow.ts` | 點哪個文字跳到哪一頁 |
| `src/generated/` | 由設計稿轉出的畫面與共用元件 |
| `tools/pen2react.py` | 轉換程式 |

畫面依視窗大小等比縮放：寬度填滿，一般高度的頁面整頁可見，長頁面上下捲動。

手機版目前只做三頁（清單上標 📱）：寬度小於 600px 時自動套用，電腦上可按「手機版預覽」。樣式在 `src/mobile.css`。

每個按鈕都能按：橘色虛線會跳轉，灰色虛線代表設計稿沒有對應畫面，按了只顯示提示。跳轉規則在 `src/flow.ts`。

設計稿改版後重新產生：`python tools/pen2react.py ../prodvigator-daybreak_v2.pen`

這個指令會覆寫 `src/generated/`，要手改某個畫面時，請先複製到別的資料夾。
畫面中的「藥問就問」是測試資料，目前直接寫在各元件裡。
