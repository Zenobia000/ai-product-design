import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import contract from "../../../../contracts/openapi.json";
import { ReopenDialog } from "./Loop";
import { RESULT_NAMES, resultName } from "./names";

const { CheckpointContext, ImpactItem } = contract.components.schemas;

it("契約裡 0→1 與 1→100 的每一種結果都有畫面名稱", () => {
  const kinds = [...CheckpointContext.properties.artifact.anyOf[0]!.enum!, ...ImpactItem.properties.item.enum];
  expect(kinds.filter((k) => !(k in RESULT_NAMES))).toEqual([]);
  expect(Object.values(RESULT_NAMES).join()).not.toContain("_");
  expect(resultName("brand_new_kind")).toBe("其他結果");
  expect(resultName("toString")).toBe("其他結果");
});

it("重做視窗不露出代號，對不到的併成一項「其他結果」", () => {
  const stale = [{ kind: "design_spec" }, { kind: "gap_questionnaire" }, { kind: "plan", version: 2 }, { kind: "x_one" }, { kind: "x_two" }];
  render(<ReopenDialog step="痛點收集" current="" preview={{ rerun: [], stale }} onConfirm={async () => {}} onClose={() => {}} />);
  expect(screen.getAllByRole("listitem").map((li) => li.textContent)).toEqual(["設計方案", "競品缺口與專家問卷", "測試計畫（v2）", "其他結果"]);
  expect(document.body.textContent).not.toMatch(/design_spec|gap_questionnaire|x_one/);
});
