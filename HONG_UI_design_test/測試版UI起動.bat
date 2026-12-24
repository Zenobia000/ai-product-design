@echo off
chcp 65001 >nul
title ProdVigator UI
cd /d "%~dp0app" || (echo 找不到 app 資料夾，請把這個檔案放在專案最外層。& pause & exit /b 1)

where node >nul 2>nul
if errorlevel 1 (
  echo 這台電腦還沒安裝 Node.js。
  echo 請到 https://nodejs.org 下載 LTS 版，安裝後再執行一次。
  pause
  exit /b 1
)

if not exist "node_modules\.bin\vite.cmd" (
  echo 第一次啟動，正在安裝套件，需要網路，請稍候...
  call npm install
  if errorlevel 1 (
    echo 安裝失敗，請檢查網路連線後再試一次。
    pause
    exit /b 1
  )
)

echo.
echo 啟動中，瀏覽器會自動開啟。要結束請直接關掉這個視窗。
echo.
call npm run dev -- --open
if errorlevel 1 (
  echo.
  echo 啟動失敗。請確認 Node.js 是 22.12 以上的版本。
  pause
)
