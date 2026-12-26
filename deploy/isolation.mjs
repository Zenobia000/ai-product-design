// 執行器的健康檢查：自己活著、只連得到內測專用埠與 AI 步驟；產品的 API、前端、預覽、宿主與公開網路都要連不到。
// 任何一項不對就是不健康，前端不會開。也可以手動跑：docker compose exec tester node /opt/isolation.mjs
import net from "node:net";

const list = (name) => process.env[name].split(",").filter(Boolean);
const connects = (address) => new Promise((done) => {
  const at = address.lastIndexOf(":"), s = net.connect({ host: address.slice(0, at), port: Number(address.slice(at + 1)) });
  const end = (ok) => { s.destroy(); done(ok); };
  s.setTimeout(3000, () => end(false)).on("connect", () => end(true)).on("error", () => end(false));
});
const check = async (address, open) => ((await connects(address)) === open ? null : `${open ? "連不到" : "連得到不該連的"} ${address}`);
const alive = fetch("http://127.0.0.1:4310/health").then((r) => (r.ok ? null : `執行器回應 ${r.status}`), () => "執行器沒有回應");
const bad = (await Promise.all([alive, ...list("MUST_REACH").map((a) => check(a, true)), ...list("MUST_NOT_REACH").map((a) => check(a, false))])).filter(Boolean);
console.log(bad.length ? `隔離不對：${bad.join("；")}` : `隔離正常：${list("MUST_NOT_REACH").length} 個位址都連不到`);
process.exit(bad.length ? 1 : 0);
