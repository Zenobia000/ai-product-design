"""文字版線框圖與 Mermaid 流程圖（Markdown 不依賴本機圖片）。"""

from __future__ import annotations

import unicodedata

from design_master.core.models import Flow, Screen

COL = 6  # 每欄字元寬
ROW = 3  # 每列行數


def display_width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def clip(text: str, width: int) -> str:
    out = ""
    for c in text:
        if display_width(out + c) > width:
            break
        out += c
    return out + " " * (width - display_width(out))


def ascii_wireframe(screen: Screen) -> str:
    regions = [r for r in screen.layout if r.w >= 1 and r.h >= 1]
    if not regions:
        return "（無線框圖資料）"
    rows = max(r.y + r.h for r in regions)
    width = 12 * COL + 1
    height = rows * ROW + 1
    grid = [[" "] * width for _ in range(height)]
    labels: list[tuple[int, int, int, str]] = []
    for r in regions:
        x0 = max(0, min(11, r.x)) * COL
        x1 = min(12, max(r.x, 0) + r.w) * COL
        y0, y1 = r.y * ROW, (r.y + r.h) * ROW
        for x in range(x0, x1 + 1):
            for y in (y0, y1):
                grid[y][x] = "+" if x in (x0, x1) else ("-" if grid[y][x] in " -" else grid[y][x])
        for y in range(y0 + 1, y1):
            for x in (x0, x1):
                grid[y][x] = "|"
        label = r.name + (f" [{','.join(c.split('-', 1)[-1] for c in r.component_ids)}]" if r.component_ids else "")
        labels.append((y0 + 1, x0 + 1, x1 - x0 - 1, label))
    lines = ["".join(row) for row in grid]
    # 以顯示寬度插入中文標籤；同一行由右往左插入，避免索引位移
    for y, x, w, label in sorted(labels, key=lambda t: (t[0], -t[1])):
        line = lines[y]
        prefix = line[:x]
        text = clip(label, max(1, w))
        rest = line[x + w :]
        lines[y] = prefix + text + rest
    return "\n".join(lines)


def mermaid_flow(flow: Flow) -> str:
    out = ["flowchart TD"]
    for st in flow.steps:
        label = f"{st.actor}：{st.action}".replace('"', "'")
        if st.screen_id:
            label += f"<br/>{st.screen_id}"
        out.append(f'  {st.id.replace("-", "_")}["{label}"]')
    ids = {st.id for st in flow.steps}
    for i, st in enumerate(flow.steps):
        nexts = [n for n in st.next if n in ids]
        if not nexts and not st.next and i + 1 < len(flow.steps):
            nexts = [flow.steps[i + 1].id]
        for n in nexts:
            out.append(f"  {st.id.replace('-', '_')} --> {n.replace('-', '_')}")
    return "\n".join(out)
