// 把模型輸出的修改套用到文字上。純計算，不碰檔案；任何一筆有疑問就整次失敗，不猜測。
import type { ChangePlan, Revision } from "../../shared/generated/change.schema.d.ts";
import type { FileEdits } from "../../shared/generated/model-outputs.schema.d.ts";

export type PlanItem = ChangePlan["items"][number];
export type Edited = { text: string; planItemIds: string[] };

export class RevisionFailure extends Error {
  readonly code: NonNullable<Revision["error"]>["code"];
  constructor(code: RevisionFailure["code"], message: string, options?: ErrorOptions) { super(message, options); this.name = "RevisionFailure"; this.code = code; }
}

const short = (text: string) => (text.length > 60 ? `${text.slice(0, 60)}…` : text);
const usesCrlf = (text: string) => text.includes("\r\n") && !/(^|[^\r])\n/.test(text);
/** 全檔都用 Windows 換行時，交給模型的是一般換行，寫回時還原；其餘內容一字不差。 */
export const forModel = (text: string): string => (usesCrlf(text) ? text.replaceAll("\r\n", "\n") : text);

// 照瀏覽器的讀法找外部主機：\/ 與 \ 視同 /，跳脫字元與 HTML 實體先還原，@ 前面的帳號不是主機。
// 執行時才拼出來的網址這裡看不到，由測試時的連線限制擋下。規則與 Python 版 agents/testing/revise.py 相同。
const ESCAPED = /\\u\{([0-9a-f]{1,6})\}|\\u([0-9a-f]{4})|\\x([0-9a-f]{2})|&#x([0-9a-f]{1,6});?|&#([0-9]{1,7});?|&(sol|bsol|colon|commat|period|quot|apos|tab|newline);/gi;
const ENTITY: Record<string, string> = { sol: "/", bsol: "\\", colon: ":", commat: "@", period: ".", quot: '"', apos: "'", tab: "\t", newline: "\n" };
const WITH_SCHEME = /\b(?:https?|wss?|ftp):((?:[\t\r\n]*[\\/])*)[\t\r\n]*([^\s"'`<>()\\/?#,;]+)/gi;
const WITHOUT_SCHEME = /["'`(=]\s*[\\/]{2,}([^\s"'`<>()\\/?#,;]+)/g;
const NAME = /^(?:[^\s.]+(?:\.[^\s.]+)+\.?|localhost|\[.*\]?)$/i;
const decoded = (text: string) => text.replace(ESCAPED, (_, a, b, c, d, e, name) => {
  if (name) return ENTITY[name.toLowerCase()]!;
  const code = e ? parseInt(e, 10) : parseInt(a ?? b ?? c ?? d, 16);
  return code < 0x110000 ? String.fromCodePoint(code) : "";
});
const hostOf = (authority: string) => authority.slice(authority.lastIndexOf("@") + 1).replace(/:\d*$/, "").toLowerCase();
function hosts(source: string): string[] {
  const text = decoded(source);
  const found = [...text.matchAll(WITH_SCHEME)].map((m) => ({ host: hostOf(m[2]!), sure: m[1]!.replace(/\s/g, "").length >= 2 }));
  found.push(...[...text.matchAll(WITHOUT_SCHEME)].map((m) => ({ host: hostOf(m[1]!), sure: false })));
  return found.filter(({ host, sure }) => host && (sure || NAME.test(host))).map(({ host }) => host);
}

/** items：已勾選的項目；files：這些項目列出的檔案目前的內容。回傳真的有改變的檔案。 */
export function applyEdits(items: readonly PlanItem[], files: ReadonlyMap<string, string>, edits: FileEdits["edits"]): Map<string, Edited> {
  const work = new Map([...files].map(([path, text]) => [path, { text: forModel(text), crlf: usesCrlf(text), planItemIds: new Set<string>() }]));
  const known = new Set(hosts([...files.values(), ...items.flatMap((i) => [i.purpose, i.approach, i.expectedEffect, i.tradeoffs])].join("\n")));
  for (const { planItemId, path, oldText, newText } of edits) {
    const item = items.find((i) => i.planItemId === planItemId), file = work.get(path);
    if (!item || !file || !item.files.includes(path)) throw new RevisionFailure("outside_confirmed_scope", "AI 想修改你沒有確認的項目或檔案，所以沒有套用任何修改。");
    const from = file.crlf ? oldText.replaceAll("\r\n", "\n") : oldText, to = file.crlf ? newText.replaceAll("\r\n", "\n") : newText;
    const added = hosts(newText).find((host) => !known.has(host));
    if (added) throw new RevisionFailure("outside_confirmed_scope", `AI 想加入計畫沒有寫明的外部網址（${short(added)}），所以沒有套用任何修改。`);
    const at = from ? file.text.indexOf(from) : -1;
    if (at < 0) throw new RevisionFailure("check_failed", `「${short(item.purpose)}」沒有完成：在 ${path} 找不到要修改的那段內容。`);
    if (file.text.indexOf(from, at + 1) >= 0) throw new RevisionFailure("check_failed", `「${short(item.purpose)}」沒有完成：要修改的內容在 ${path} 出現不只一次，無法確定是哪一處。`);
    if (from === to) continue; // 沒有改變，不算完成這個項目
    file.text = file.text.slice(0, at) + to + file.text.slice(at + from.length);
    const whole = hosts(file.text).find((host) => !known.has(host)); // 網址的一半可能原本就在檔案裡
    if (whole) throw new RevisionFailure("outside_confirmed_scope", `改完後多出計畫沒有寫明的外部網址（${short(whole)}），所以沒有套用任何修改。`);
    file.planItemIds.add(planItemId);
  }
  const changed = new Map<string, Edited>();
  for (const [path, { text, crlf, planItemIds }] of work) {
    const next = crlf ? text.replaceAll("\n", "\r\n") : text;
    if (next !== files.get(path)) changed.set(path, { text: next, planItemIds: items.map((i) => i.planItemId).filter((id) => planItemIds.has(id)) });
  }
  const undone = items.filter((i) => ![...changed.values()].some((f) => f.planItemIds.includes(i.planItemId)));
  if (undone.length) throw new RevisionFailure("check_failed", `AI 無法安全完成這些項目，所以沒有交付只改一部分的版本：${undone.slice(0, 20).map((i) => `「${short(i.purpose)}」`).join("、")}。`);
  return changed;
}
