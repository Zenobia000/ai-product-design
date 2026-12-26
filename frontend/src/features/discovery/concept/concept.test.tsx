import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";

describe("剛要求的功能要重選範圍", () => {
  it("標出來並先勾好；取消後不會自己勾回來", async () => {
    renderApp("/projects/demo-asked/discovery/concept");
    const asked = await screen.findByRole("checkbox", { name: /匯出報表.*（你剛要求的）/ });
    expect(asked).toBeChecked();
    expect(screen.getByRole("checkbox", { name: /拍照記帳/ })).not.toBeChecked();
    expect(screen.getByText("要保留的功能也要勾")).toBeInTheDocument();
    await userEvent.click(asked);
    await userEvent.click(screen.getByRole("checkbox", { name: /拍照記帳/ }));
    expect(asked).not.toBeChecked();
  });

  it("沒有新要求時照舊：什麼都不先勾", async () => {
    renderApp("/projects/demo-concept/discovery/concept");
    expect(await screen.findByRole("checkbox", { name: /拍照記帳/ })).not.toBeChecked();
    expect(screen.queryByText("要保留的功能也要勾")).not.toBeInTheDocument();
  });
});

type Said = ["support" | "refute" | "reserved", string];
const book = (...hyps: Said[][]) => ({
  version: 1, five_w1h: [], unverified: [], stats: { items: 8, research: 3 },
  sections: hyps.length ? [{ id: "hypotheses", title: "要驗證的假設", status: "partial", items: hyps.map((said, i) => ({
    label: `假設 ${i + 1}`, text: `第 ${i + 1} 條`, source: "ai_simulated",
    ...(said.length && { testimonies: said.map(([stance, who], j) => ({ id: `T${i}${j}`, quote: `原話 ${i}${j}`, respondent_label: who, stance })) }),
  })) }] : [],
});
const open = async (concept: object) => {
  server.use(http.get("/api/projects/:pid/concept", () => HttpResponse.json(concept)));
  renderApp("/projects/demo-concept/discovery/concept");
  await screen.findByText("有研究依據 3／8 項");
};

describe("受訪者怎麼說假設", () => {
  it.each([
    ["只有支持", book([["support", "A"], ["support", "A"], ["support", "B"]]), "1 條假設，1 條有受訪者支持", "2 位受訪者支持", null],
    ["只有反駁", book([["refute", "A"]], []), "2 條假設，0 條有受訪者支持，1 條只有反駁", "1 位受訪者反駁", "還有 1 條假設沒有受訪者說法"],
    ["說法不一，同一人兩邊各算 1 位", book([["support", "A"], ["refute", "A"]]), "1 條假設，0 條有受訪者支持，1 條說法不一", "說法不一：1 位支持、1 位反駁", null],
    ["支持但有保留", book([["support", "A"], ["reserved", "B"]]), "1 條假設，1 條有受訪者支持", "1 位受訪者支持、1 位有保留", null],
    ["都沒有說法", book([], []), "2 條假設，都還沒有受訪者說法", null, "尚未用真人驗證"],
    ["沒有假設", book(), "還沒有列出要驗證的假設", null, "尚未用真人驗證"],
  ])("%s", async (_, concept, fact, label, gap) => {
    await open(concept);
    expect(screen.getByText(fact)).toBeInTheDocument();
    if (gap) expect(screen.getAllByText(gap)).toHaveLength(2);
    else expect(screen.queryByText(/尚未用真人驗證|沒有受訪者說法/)).not.toBeInTheDocument();
    if (!label) return;
    await userEvent.click(screen.getByRole("button", { name: "開啟報告" }));
    expect(await screen.findByText(label)).toBeInTheDocument();
    expect(screen.getByText(/原話 00/)).toHaveTextContent("受訪者 A・證言 T00");
  });
});
