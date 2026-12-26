/** 概念書「要驗證的假設」：受訪者怎麼說。人數算不同的受訪者；同一人兩種都說過，兩邊各算 1 位。 */
import type { Concept, ConceptItem } from "../types";

export const STANCE = { support: "支持", refute: "反駁", reserved: "有保留", none: "提到" } as const;
type Stance = keyof typeof STANCE;

export function stances(item: ConceptItem) {
  const people = (k: Stance) => new Set(item.testimonies?.filter((t) => (t.stance ?? "none") === k).map((t) => t.respondent_label)).size;
  return (Object.keys(STANCE) as Stance[]).map((k) => ({ stance: k, people: people(k) })).filter((x) => x.people > 0);
}

const has = (item: ConceptItem, k: Stance) => stances(item).some((x) => x.stance === k);
const disputed = (item: ConceptItem) => has(item, "support") && has(item, "refute");

export function saidLabel(item: ConceptItem) {
  const said = stances(item);
  if (disputed(item)) return `說法不一：${said.map((x) => `${x.people} 位${STANCE[x.stance]}`).join("、")}`;
  return said.map((x, i) => `${x.people} 位${i ? "" : "受訪者"}${STANCE[x.stance]}`).join("、");
}

const hypotheses = (c: Concept) => c.sections.find((x) => x.id === "hypotheses")?.items ?? [];

/** 入口卡的第二個數字。 */
export function heardFacts(c: Concept) {
  const all = hypotheses(c);
  if (!all.length) return "還沒有列出要驗證的假設";
  const heard = all.filter((i) => i.testimonies?.length);
  if (!heard.length) return `${all.length} 條假設，都還沒有受訪者說法`;
  const count = (f: (i: ConceptItem) => boolean) => heard.filter(f).length;
  const against = count((i) => has(i, "refute") && !has(i, "support"));
  const split = count(disputed);
  const unsure = count((i) => !has(i, "refute") && !has(i, "support"));
  return [`${all.length} 條假設`, `${count((i) => has(i, "support") && !has(i, "refute"))} 條有受訪者支持`,
    split && `${split} 條說法不一`, against && `${against} 條只有反駁`, unsure && `${unsure} 條沒有明確支持或反駁`].filter(Boolean).join("，");
}

/** 還沒問過真人的提醒；每條假設都有受訪者說法就不用提醒。 */
export function humanGap(c: Concept) {
  const all = hypotheses(c);
  const silent = all.filter((i) => !i.testimonies?.length).length;
  if (silent === all.length) return "尚未用真人驗證";
  return silent ? `還有 ${silent} 條假設沒有受訪者說法` : null;
}
