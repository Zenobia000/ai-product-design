// 開瀏覽器的測試要輪流：整台電腦同時最多一份完整檢查，加上一份單獨執行的測試。
// 太多瀏覽器一起開會互相拖到逾時，看起來像產品有錯。
import { createServer } from "node:net";

const PREFIX = { win32: "\\\\.\\pipe\\", linux: "\0" }[process.platform];

/**
 * 等到輪到自己，回傳交還的函式。kind："check" 是 npm run check，"direct" 是單獨執行 vitest 或 playwright，"preview-ports" 是使用固定埠 4311、4312 的測試。
 * 用具名管道（Windows）或抽象 socket（Linux）當作鎖：程序結束或當掉時，系統會自動釋放。
 * 抽象 socket 的範圍是一個容器，和 4311、4312 埠的範圍相同。其他系統兩者都沒有，不排隊。
 */
export async function browserTurn(kind) {
  if (PREFIX === undefined) return () => {};
  for (let waited = false; ; waited = true) {
    const server = createServer();
    const held = await new Promise((resolve, reject) => {
      server.once("error", (error) => (error.code === "EADDRINUSE" ? resolve(false) : reject(error)));
      server.listen(`${PREFIX}ux-agent-tester-${kind}`, () => resolve(true));
    });
    if (held) return () => new Promise((resolve) => { server.close(() => resolve()); });
    if (!waited) console.log(`另一份測試正在使用${kind === "preview-ports" ? " 4311、4312 埠" : "瀏覽器"}，排隊等候中……`);
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
}

/** vitest 與 playwright 的 globalSetup；由 npm run check 啟動時已經排過隊。 */
export default async () => (process.env.UXT_BROWSER_TURN === "held" ? undefined : browserTurn("direct"));
