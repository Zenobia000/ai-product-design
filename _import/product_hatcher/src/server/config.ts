// 後端設定，只在啟動時讀一次環境變數。金鑰不放在這裡，避免被一起印出或回傳。
import { isIPv4 } from "node:net";
import { homedir } from "node:os";
import { join, relative, resolve, isAbsolute } from "node:path";

export type Config = {
  /** API 監聽的位址；修改預覽（4311、4312）不受影響，一律只聽 127.0.0.1。 */
  host: string;
  port: number;
  /** 可接受的主機名稱（小寫）；沒有寫埠的，就是 port。 */
  allowedHosts: readonly string[];
  /** 呼叫這個服務的每個請求都要帶的 token（backend → tester）。 */
  internalToken: string;
  /** 這個服務呼叫 backend 的 /internal/agent-steps/* 時用的 token；和上面那個不同，兩個方向才不會互相冒用。 */
  backendToken: string;
  /** backend 只提供 /internal/agent-steps/* 的位址。 */
  backendUrl: string;
  /** 不可當作受測對象的產品服務：「主機」或「主機:埠」。backendUrl 與本服務一定會擋，不必列；沒有設定時擋本機的 8000（backend 的公開 API）。 */
  blockedHosts: readonly string[];
  /** 可以受測的預覽主機：「主機」或「主機:埠」。本機名稱與 *.localhost 一定可以，不必列。 */
  targetHosts: readonly string[];
  /** 受測網頁能不能從公開網路讀取圖片、樣式、字型與程式檔。 */
  publicAssets: boolean;
  /** 受測版本的 <名稱>.localhost 實際在哪一台主機。 */
  previewUpstream: { host: string; port: number } | null;
  /** 專案、測試紀錄與修改版。 */
  dataDir: string;
  /** 加密後的金鑰與測試帳號；依 ADR-0003 不可放在 dataDir 內。 */
  secretsDir: string;
  modelId: string;
  /** Claude 的位址；只有測試會改成本機假伺服器。 */
  modelBaseUrl: string;
};

export const HOST = "127.0.0.1";

/** 預設只聽本機。給其他容器連線時改 UXT_HOST，並且一定要列出它們使用的主機名稱，否則 Host 檢查會擋下所有請求。 */
function listenOn(env: NodeJS.ProcessEnv): Pick<Config, "host" | "allowedHosts"> {
  const host = env.UXT_HOST || HOST, names = (env.UXT_ALLOWED_HOSTS ?? "").split(",").map((name) => name.trim().toLowerCase()).filter(Boolean);
  if (!isIPv4(host)) throw new Error("UXT_HOST 必須是 IPv4 位址，例如 0.0.0.0");
  const wrong = names.find((name) => !/^[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:\d{1,5})?$/.test(name));
  if (wrong) throw new Error(`UXT_ALLOWED_HOSTS 只能是主機名稱或「名稱:埠」，用逗號分開；不接受 ${wrong}`);
  if (!host.startsWith("127.") && !names.length) throw new Error("UXT_HOST 不是本機時，必須用 UXT_ALLOWED_HOSTS 列出可接受的主機名稱，例如 tester");
  return { host, allowedHosts: [HOST, "localhost", ...names] };
}

/** 沒有設定就不啟動：同網路的任何容器都連得到這個服務，不能有「忘了設」的狀態。錯誤訊息不含內容。 */
function tokens(env: NodeJS.ProcessEnv): Pick<Config, "internalToken" | "backendToken"> {
  const read = (name: string) => {
    const value = env[name] ?? "";
    if (!/^[\x21-\x7e]{32,}$/.test(value)) throw new Error(`必須設定 ${name}：至少 32 個字元，只用英文、數字與符號，不含空白`);
    return value;
  };
  const internalToken = read("UXT_INTERNAL_TOKEN"), backendToken = read("UXT_BACKEND_TOKEN");
  if (internalToken === backendToken) throw new Error("UXT_INTERNAL_TOKEN 與 UXT_BACKEND_TOKEN 不可相同");
  return { internalToken, backendToken };
}

/** AI 步驟送到哪裡，以及哪些產品服務不能受測。token 會送到這個位址，所以只由部署設定。 */
function services(env: NodeJS.ProcessEnv): Pick<Config, "backendUrl" | "blockedHosts" | "targetHosts"> {
  const url = env.UXT_BACKEND_URL || "http://127.0.0.1:8001";
  const hosts = (variable: string, normal = "") => {
    const names = (env[variable] || normal).split(",").map((name) => name.trim().toLowerCase()).filter(Boolean), wrong = names.find((name) => !/^[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:\d{1,5})?$/.test(name));
    if (wrong) throw new Error(`${variable} 只能是主機名稱或「名稱:埠」，用逗號分開；不接受 ${wrong}`);
    return names;
  };
  if (!/^http:\/\/[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:\d{1,5})?\/?$/i.test(url) || !URL.canParse(url)) throw new Error("UXT_BACKEND_URL 必須是「http://主機:埠」，例如 http://backend:8001");
  return { backendUrl: new URL(url).origin, blockedHosts: hosts("UXT_BLOCKED_HOSTS", `${HOST}:8000`), targetHosts: hosts("UXT_TARGET_HOSTS") };
}

/** 受測網頁能連到哪裡。放行的網址仍可能夾帶網頁看得到的內容，測真實資料時要設 UXT_PUBLIC_ASSETS=0。 */
function outbound(env: NodeJS.ProcessEnv): Pick<Config, "publicAssets" | "previewUpstream"> {
  const assets = env.UXT_PUBLIC_ASSETS || "1", upstream = env.UXT_PREVIEW_UPSTREAM || null, parts = upstream && /^([a-z0-9]([a-z0-9.-]*[a-z0-9])?):(\d{1,5})$/i.exec(upstream);
  if (!["0", "1"].includes(assets)) throw new Error("UXT_PUBLIC_ASSETS 只能是 1（可讀取公開網路的圖片、樣式、字型與程式檔）或 0（完全不連）");
  if (upstream && (!parts || Number(parts[3]) < 1 || Number(parts[3]) > 65535)) throw new Error("UXT_PREVIEW_UPSTREAM 必須是「主機名稱:埠」，例如 preview:4174");
  return { publicAssets: assets === "1", previewUpstream: parts ? { host: parts[1]!.toLowerCase(), port: Number(parts[3]) } : null };
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  const home = join(env.LOCALAPPDATA || join(homedir(), "AppData", "Local"), "ux-agent-tester");
  const port = Number(env.UXT_PORT || 4310);
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error("UXT_PORT 必須是 1～65535 的整數");
  const dataDir = resolve(env.UXT_DATA_DIR || join(home, "data")), secretsDir = resolve(env.UXT_SECRETS_DIR || join(home, "secrets"));
  const fromData = relative(dataDir, secretsDir);
  if (!isAbsolute(fromData) && !/^\.\.([\\/]|$)/.test(fromData)) throw new Error("UXT_SECRETS_DIR 不可放在資料夾 UXT_DATA_DIR 內");
  // 金鑰會送到這個位址，所以只允許改成這台電腦。
  const modelBaseUrl = env.UXT_MODEL_BASE_URL || "https://api.anthropic.com";
  if (env.UXT_MODEL_BASE_URL && !/^http:\/\/127\.0\.0\.1:\d+$/.test(modelBaseUrl)) throw new Error("UXT_MODEL_BASE_URL 只能是 http://127.0.0.1:<埠>，供測試使用");
  return {
    ...listenOn(env),
    ...tokens(env),
    ...services(env),
    ...outbound(env),
    port,
    dataDir,
    secretsDir,
    modelId: "claude-opus-5-6",
    modelBaseUrl,
  };
}
