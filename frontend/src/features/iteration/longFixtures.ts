/** 示範專案 demo-long 的改版資料：多個方案與改動、好幾版、很多條需求。 */
import type { Schemas } from "../../shared/api/types";
import { closingPrd, proposalSet, revision, versions } from "./fixtures";

const LONG = "把預約入口放到首頁第一屏，同時保留原本的最新消息與開放時間，手機寬度時改成固定在畫面下方，讓第一次來的人不用捲動就看得到。";
const range = (n: number) => Array.from({ length: n }, (_, i) => i + 1);
const changes = range(8).map((n) => ({ text: `${n}. ${LONG}`, issue_ids: [`iss_demo-${n}`, `iss_demo-${n + 1}`] }));

export const longProposalSet: Schemas["ProposalSet"] = {
  ...proposalSet,
  proposals: range(2).map((n) => ({ ...proposalSet.proposals![0]!, id: `prp_demo-${n}`, label: n === 1 ? "A" : "B", title: `${LONG.slice(0, 30)}（方案 ${n}）`, summary: LONG, tradeoff: LONG, expected_effect: LONG, changes, unverified: [LONG, LONG] })),
};

export const longRevisions: Schemas["Revision"][] = range(5).map((n) => ({
  ...revision(), id: `rev_demo-${n}`, base_version: n, to_version: n + 1, changes, unverified: [LONG, LONG], note: LONG,
}));

export const longVersions: Schemas["Version"][] = range(6).map((n) => ({ ...versions[n === 1 ? 0 : 1]!, version: n }));

export const longClosingPrd: Schemas["ClosingPrd"] = {
  ...closingPrd, title: "範例專案結案 PRD：公共空間座位預約服務第二次改版（含手機寬度調整）",
  sections: range(5).map((n) => ({ title: `章節 ${n}`, body: LONG.repeat(3) })),
  requirements: range(15).map((n) => ({ ...closingPrd.requirements![0]!, id: `req_demo-${n}`, text: LONG, acceptance: [LONG, LONG] })),
};
