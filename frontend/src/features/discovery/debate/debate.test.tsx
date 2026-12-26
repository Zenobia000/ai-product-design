/** P06 報告：用後端示範資料 DEBATE，對照規格算好的結果（docs/design/mvp-screens.md §1.3）。 */
import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { PersonaDebate } from "../types";
import { Report } from "./DebatePage";
import fixture from "./debate.fixture.json";

const demo = () => structuredClone(fixture) as unknown as PersonaDebate;
const question = () => within(screen.getByRole("region", { name: "第 1 題" }));
const card = (name: string) => within(question().getByRole("article", { name }));
const names = (heading: RegExp) =>
  within(question().getByRole("heading", { name: heading }).parentElement!).getAllByRole("article").map((a) => a.getAttribute("aria-label"));

describe("P06 報告", () => {
  it("依一開始的立場分欄，人數等於卡片數", () => {
    render(<Report d={demo()} />);
    expect(names(/^一開始主張「只做同校面交」（2 人）$/)).toEqual(["小芸", "佩君"]);
    expect(names(/^一開始主張「也要能寄送」（3 人）$/)).toEqual(["阿哲", "志明", "怡安"]);
    expect(names(/^一開始沒有選邊（1 人）$/)).toEqual(["雅婷"]);
    expect(screen.queryByText(/正方|反方/)).not.toBeInTheDocument();
  });

  it("小結的人數由發言的立場算；共識一點一行放在卡片下面，不進小結", () => {
    render(<Report d={demo()} />);
    const top = within(question().getByRole("group", { name: "小結" }));
    expect(top.getByText("最後：6 人中，4 人傾向「只做同校面交」、1 人傾向「也要能寄送」、1 人沒有選邊")).toBeInTheDocument();
    expect(top.queryByText(/面交要有預約和提醒/)).not.toBeInTheDocument();
    const agreed = within(question().getByRole("heading", { name: "AI 整理的共識" }).parentElement!).getAllByRole("listitem");
    expect(agreed.map((li) => li.textContent)).toEqual(["面交要有預約和提醒", "冷門課的書可能不夠，要另外處理"]);
  });

  it("改變想法的人顯示轉到最後立場的那一則原話", () => {
    render(<Report d={demo()} />);
    expect(card("阿哲").getByText("後來改變想法").parentElement).toHaveTextContent("改為傾向「只做同校面交」");
    expect(card("阿哲").getByText("「有固定時段的話，我願意只做面交。」")).toBeInTheDocument();
    expect(card("志明").getByText("後來改變想法").parentElement).toHaveTextContent("改為沒有選邊");
    expect(card("雅婷").getByText("後來改變想法").parentElement).toHaveTextContent("改為傾向「只做同校面交」");
    expect(card("怡安").getByText("立場沒變")).toBeInTheDocument();
    expect(card("怡安").getByText("看怡安的其他發言（2 則）")).toBeInTheDocument();
    expect(question().getByText("依順序看整場辯論（18 則）")).toBeInTheDocument();
  });

  it("有兩句小結時接在人數那一行後面", () => {
    const d = demo();
    d.questions[0]!.pro_concern = "運費比書貴";
    d.questions[0]!.con_concern = "畢業後書賣不掉";
    render(<Report d={d} />);
    const top = within(question().getByRole("group", { name: "小結" }));
    expect(top.getByText("主張「只做同校面交」的人在意：運費比書貴")).toBeInTheDocument();
    expect(top.getByText("主張「也要能寄送」的人在意：畢業後書賣不掉")).toBeInTheDocument();
    const lines = question().getByRole("group", { name: "小結" }).textContent!;
    expect(lines.indexOf("最後：")).toBeLessThan(lines.indexOf("的人在意"));
  });

  it("全部同一邊時寫幾人都傾向哪邊", () => {
    const d = demo();
    d.questions[0]!.turns = d.questions[0]!.turns.filter((t) => t.persona_id === "P1" || t.persona_id === "P3");
    render(<Report d={d} />);
    expect(screen.getByText("最後：2 人都傾向「只做同校面交」")).toBeInTheDocument();
  });

  it("單邊提醒、人數相同、沒有發言的人設", () => {
    const d = demo();
    const q = d.questions[0]!;
    q.turns = q.turns.filter((t) => t.persona_id === "P1" || t.persona_id === "P6");
    q.one_sided = true;
    q.one_sided_note = "最後一輪沒有人反對。";
    q.common_ground = [];
    render(<Report d={d} />);
    expect(screen.getByText("最後一輪沒有人反對。")).toBeInTheDocument();
    expect(screen.getByText("最後：2 人中，1 人傾向「只做同校面交」、1 人傾向「也要能寄送」，兩邊一樣多")).toBeInTheDocument();
    expect(screen.getAllByRole("article")).toHaveLength(2);
    expect(screen.queryByRole("heading", { name: /一開始沒有選邊/ })).not.toBeInTheDocument();
  });
});
