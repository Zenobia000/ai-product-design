// 點擊跳轉設定：{ 畫面 id: { 畫面上的文字: 目標畫面 id } }
// 文字要和畫面上完全一樣。想增加可點的地方，改這個檔案就好。
export const flow: Record<string, Record<string, string>> = {
  APp94: { '我有一個想法': 'S9bD7', '按一下開始說': 'S9bD7', '我已經有原型或產品': 'ZQ8ze', '繼續「藥問就問」等你選方案': 'sC1WU' },
  mkKri: { '我有一個想法': 'S9bD7', '按一下開始說': 'S9bD7', '我已經有原型或產品': 'ZQ8ze', '新增專案': 'APp94' },
  S9bD7: { '就照這樣開始': 'JRes7' },
  JRes7: { '採納 2 個痛點': 'A2wRq' },
  A2wRq: { '開啟報告': 'd6Eexs', '開啟報告回答': 'd6Eexs' },
  d6Eexs: { '直接產出產品計劃': 'OtEI0', '用問卷進行假設驗證': 'NmTxF' },
  NmTxF: { '寄出問卷': 'yXwb9', '直接進行訪談': 'yXwb9' },
  yXwb9: { '開啟報告': 'nmV0k', '直接採納並進行下一步': 'OtEI0' },
  nmV0k: { '採納結論': 'OtEI0' },
  OtEI0: { '開啟概念書': 'uFY6n', '開啟概念書回答': 'uFY6n' },
  uFY6n: { '開始設計介面': 'TfxGa' },
  TfxGa: { '產出原型': 'NWiju' },
  NWiju: { '送去測試': 'm4ONLF' },
  ZQ8ze: { '建立測試計畫': 'm4ONLF' },
  m4ONLF: { '新增人設': 'Vkjs1', '開始內測': 'j0oNS' },
  Vkjs1: { '手動輸入': 'm4ONLF' },
  j0oNS: { '停止內測': 'm4ONLF', '正在內測・1 分 02 秒': 'rpj4O' },
  rpj4O: { '卡點熱點圖': 'D4eok', '拿去給真人測': 'P7o4j', '不測真人，直接改介面': 'sC1WU' },
  D4eok: { '點擊圖': 'rpj4O', '分析': 'rpj4O', '拿去測': 'P7o4j', '修改': 'sC1WU' },
  P7o4j: { '進入訪談室': 'IoGgj', '開始訪談': 'IoGgj' },
  IoGgj: { '結束訪談': 'gJUbd' },
  m39kHm: { '結束訪談': 'gJUbd' },
  gJUbd: { '確認並送出': 'a0RtWi' },
  CYTZ5: { '確認並送出': 'a0RtWi' },
  a0RtWi: { '進入改版': 'sC1WU' },
  sC1WU: { '確認': 'llf6a', 'A 流程精簡': 'llf6a', 'B 引導式操作': 'llf6a' },
  llf6a: { '停止修改': 'sC1WU', '正在改第 3 項': 'X9dTv4' },
  X9dTv4: { '交給真人測試': 'pkgbH', '維持目前版本，先不測': 'gUTwy' },
  pkgbH: { '採納改版': 'gUTwy' },
  gUTwy: { '看那一版': 'DzUbI' },
  vHnnm: { '從一個想法開始': 'kHdiq', '已經有原型或產品': 'p9rrt' },
  xs1gH: { '採納方案 A': 'p9rrt' },
  qvkMO: { '採納結論': 'xs1gH' },
  p9rrt: { '拿去測': 'r77x5' },
  r77x5: { '採納改版': 'm4po5u' },
}

// 左側專案導覽（所有畫面通用）
export const navFlow: Record<string, string> = {
  '產品需求': 'S9bD7',
  '研究中心': 'yXwb9',
  '設計方案': 'TfxGa',
  '開發原型': 'NWiju',
  '測試驗證': 'a0RtWi',
  '決策紀錄': 'gUTwy',
  '交付文件': 'DzUbI',
}

// 頂部階段列：階段名稱 → 對應的專案導覽項目
export const railFlow: Record<string, string> = {
  '需求': '產品需求',
  '研究': '研究中心',
  '設計': '設計方案',
  '開發': '開發原型',
  '測試': '測試驗證',
}

// 「工作台版本（另一版）」的畫面，導覽留在同一版裡
export const workbench = ['vHnnm', 'xs1gH', 'kHdiq', 'qvkMO', 'p9rrt', 'r77x5', 'dOPtM', 'm4po5u']
export const workbenchNav: Record<string, string> = {
  '產品需求': 'kHdiq',
  '研究中心': 'qvkMO',
  '設計方案': 'xs1gH',
  '開發原型': 'p9rrt',
  '測試驗證': 'r77x5',
  '決策紀錄': 'dOPtM',
  '交付文件': 'm4po5u',
}

// 依元件名稱跳轉（所有畫面通用）。'back' 表示回上一個畫面
export const nameFlow: Record<string, string> = {
  'Logo': 'APp94',
  'Back': 'APp94',
  'Mic Button Hero': 'S9bD7',
  '關閉 Button': 'back',
  '取消 Button': 'back',
}

// 依文字跳轉（所有畫面通用）
export const globalFlow: Record<string, string> = {
  '新增專案': 'APp94',
  '看那次決策': 'gUTwy',
  '看證言': 'nmV0k',
}

// 不是按鈕元件、但看起來可以點的文字
export const linkTexts = ['改', '補', '看原文', '版本紀錄', '修改', '暫存', '調整', '確認', '駁回', '重試']
