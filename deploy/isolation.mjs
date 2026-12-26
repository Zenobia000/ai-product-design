// 執行器的健康檢查：自己活著、只連得到內測專用埠與 AI 步驟；產品的 API、前端、預覽、宿主與公開網路都要連不到。
// 前端要等這裡健康才開，所以第一次檢查時前端還不存在，「連不到」不能當證據：
// 位址只要回「拒絕連線」就算不對（網路是通的），另外直接看執行器接了哪些網路。
// 任何一項不對就是不健康，前端不會開。也可以手動跑：docker compose exec tester node /opt/isolation.mjs
import net from "node:net";
import { networkInterfaces } from "node:os";

const blank = ["MUST_REACH", "MUST_NOT_REACH", "ONLY_NETWORK"].filter((name) => !process.env[name]?.replaceAll(",", "").trim());
if (blank.length) {                     // 沒有清單就等於沒有檢查，不可以當成正常
  console.log(`隔離不對：沒有設定 ${blank.join("、")}`);
  process.exit(1);
}
const list = (name) => (process.env[name] ?? "").split(",").map((a) => a.trim()).filter(Boolean);
// open：連上；refused：對方拒絕，但走得到；其他（沒有路、名稱查不到、沒有回應）：走不到
const reach = (address) => new Promise((done) => {
  const at = address.lastIndexOf(":"), s = net.connect({ host: address.slice(0, at), port: Number(address.slice(at + 1)) });
  const end = (how) => { s.destroy(); done(how); };
  s.setTimeout(3000, () => end("timeout")).on("connect", () => end("open")).on("error", (e) => end(e.code === "ECONNREFUSED" ? "refused" : e.code));
});
const must = async (address) => ((await reach(address)) === "open" ? null : `連不到 ${address}`);
const mustRefuse = async (address) => ((await reach(address)) === "open" ? `連得到不該連的 ${address}` : null);
const mustNot = async (address) => {
  const how = await reach(address);
  return how === "open" || how === "refused" ? `${how === "open" ? "連得到不該連的" : "走得到不該到的（沒有程式在聽）"} ${address}` : null;
};
const addresses = Object.values(networkInterfaces()).flat().filter((a) => !a.internal && !a.address.startsWith("fe80:")).map((a) => a.address);
const extra = addresses.filter((a) => !a.startsWith(process.env.ONLY_NETWORK.trim()));
const alive = fetch("http://127.0.0.1:4310/health").then((r) => (r.ok ? null : `執行器回應 ${r.status}`), () => "執行器沒有回應");
const bad = (await Promise.all([alive, ...list("MUST_REACH").map(must), ...list("MUST_REFUSE").map(mustRefuse), ...list("MUST_NOT_REACH").map(mustNot)])).filter(Boolean);
if (extra.length) bad.push(`多接了網路 ${extra.join("、")}`);
console.log(bad.length ? `隔離不對：${bad.join("；")}` : `隔離正常：${list("MUST_REFUSE").length + list("MUST_NOT_REACH").length} 個位址都連不到`);
process.exit(bad.length ? 1 : 0);
