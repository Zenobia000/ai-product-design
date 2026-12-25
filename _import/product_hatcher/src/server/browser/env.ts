// 傳給 Chromium 的環境變數。只列必要的，其餘（金鑰、token、部署設定）一律不傳：受測網頁攻破瀏覽器時才沒有東西可拿。
const LINUX = ["PATH", "HOME", "TMPDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_RUNTIME_DIR", "FONTCONFIG_PATH", "FONTCONFIG_FILE"];
const WINDOWS = ["PATH", "PATHEXT", "SystemRoot", "SystemDrive", "windir", "ComSpec", "TEMP", "TMP", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "USERNAME", "LOCALAPPDATA", "APPDATA", "ProgramData", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "OS"];

export function browserEnv(env: NodeJS.ProcessEnv = process.env, platform: NodeJS.Platform = process.platform): Record<string, string> {
  const windows = platform === "win32", names = new Set((windows ? WINDOWS : LINUX).map((n) => (windows ? n.toLowerCase() : n)));
  const kept = Object.fromEntries(Object.entries(env).filter((e): e is [string, string] => e[1] !== undefined && names.has(windows ? e[0].toLowerCase() : e[0])));
  // context 的 locale 管不到日期欄位等瀏覽器內建介面；Linux 依環境變數決定，不設就是英文的「月/日/年」，中文字型也會選錯。
  return platform === "linux" ? { ...kept, LANG: "zh_TW.UTF-8", LANGUAGE: "zh_TW" } : kept;
}
