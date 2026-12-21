# ai-09：WMI 回報 VRAM 只有 4 GB

> 類別：AI｜記錄者：AI科學家｜發生於：T44｜日期：2026-12-21

## 症狀

`Get-CimInstance Win32_VideoController` 顯示 RX 5700 XT 的 `AdapterRAM` 是 4,293,918,720（約 4 GB），但這張卡實際有 8 GB。

## 根因

`AdapterRAM` 是 32 位元欄位，最大約 4 GB，超過會被截斷。

## 怎麼修

改讀登錄檔 `HKLM:\SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0*` 的 `HardwareInformation.qwMemorySize`（64 位元），得到 8 GB。Ollama 日誌的 `inference compute ... total="8.0 GiB"` 也可佐證。

## 學到什麼

硬體數字要用兩個來源互相驗證；遇到「剛好 4 GB」要懷疑 32 位元上限。

## 給 AI 的處理步驟

1. 看到 AdapterRAM ≈ 4,294,967,295 或 4 GB 整數附近 → 不採信。
2. 讀登錄檔 `qwMemorySize`，或 `nvidia-smi`（NVIDIA 卡）。
3. 有裝 Ollama 時，以日誌的 `inference compute` 為準。
4. 回報時註明數字來源。
