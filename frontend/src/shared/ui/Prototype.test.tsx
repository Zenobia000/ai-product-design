import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { PrototypeFrame } from "./Prototype";

const sandbox = (src: string) => {
  const view = render(<PrototypeFrame src={src} title="預覽" />);
  const value = screen.getByTitle("預覽").getAttribute("sandbox");
  view.unmount();
  return value;
};

test("來源和主畫面不同的預覽才給 allow-same-origin", () => {
  expect(sandbox("http://prj_a-v1.localhost:4173/preview/prj_a/v1/")).toBe("allow-scripts allow-forms allow-same-origin");
  expect(sandbox(`${location.protocol}//${location.hostname}:4173/preview/x/v1/`)).toBe("allow-scripts allow-forms allow-same-origin");
});

test("同源、相對路徑與非網頁網址都不給", () => {
  for (const src of ["/demo/page.html", "page.html", `${location.origin}/x`, "data:text/html,hi"])
    expect(sandbox(src)).toBe("allow-scripts allow-forms");
});
