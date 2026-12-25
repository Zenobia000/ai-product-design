// 後端設定，只在啟動時讀一次環境變數。金鑰不放在這裡，避免被一起印出或回傳。
import { isIPv4 } from "node:net";
import { homedir } from "node:os";
import { join, relative, resolve, isAbsolute } from "node:path";

export type Config = {
  /** API 監聽的位址；修改預覽（4311、4312）不受影響，一律只聽 127.0.0.1。 */
  host: string;
  port: number;
  /** 可接受的 Host 標頭（小寫，含埠）。 */
  allowedHosts: readonly string[];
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
function listenOn(env: NodeJS.ProcessEnv, port: number): Pick<Config, "host" | "allowedHosts"> {
  const host = env.UXT_HOST || HOST, names = (env.UXT_ALLOWED_HOSTS ?? "").split(",").map((name) => name.trim().toLowerCase()).filter(Boolean);
  if (!isIPv4(host)) throw new Error("UXT_HOST 必須是 IPv4 位址，例如 0.0.0.0");
  const wrong = names.find((name) => !/^[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:\d{1,5})?$/.test(name));
  if (wrong) throw new Error(`UXT_ALLOWED_HOSTS 只能是主機名稱或「名稱:埠」，用逗號分開；不接受 ${wrong}`);
  if (!host.startsWith("127.") && !names.length) throw new Error("UXT_HOST 不是本機時，必須用 UXT_ALLOWED_HOSTS 列出可接受的主機名稱，例如 tester");
  return { host, allowedHosts: [HOST, "localhost", ...names].map((name) => (name.includes(":") ? name : `${name}:${port}`)) };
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
    ...listenOn(env, port),
    port,
    dataDir,
    secretsDir,
    modelId: "claude-opus-5-6",
    modelBaseUrl,
  };
}
