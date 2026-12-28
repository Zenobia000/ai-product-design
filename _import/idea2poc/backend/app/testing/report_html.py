"""可下載的 AI 測試報告：一個沒有任何指令碼、沒有任何外連、離線就能開的 HTML 檔。

純函式：Report（畫面用的同一份）＋讀截圖的函式 → 位元組。不讀資料庫、不碰檔案。
報告裡的文字來自受測網頁或模型，一律只當純文字：每一段都經過 html.escape，不做連結，不放進 style。
屬性裡只有這裡自己編的代號與算出來的數字。花費與內部編號不放進來。
"""
from __future__ import annotations

import base64
import html
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Callable, Mapping, Optional
from urllib.parse import quote

from .schemas import Action, Report, Run, doubted

MAX_BYTES = 30_000_000
_PNG = b"\x89PNG\r\n\x1a\n"
CSP = "default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
AI_NOTICE = "AI 模擬，不是真人測試"
CHECK_NOTICE = "分享前請先看過截圖，裡面可能有個人資料或內部內容"

_SEVERITY = {"blocker": "阻斷", "major": "重大阻礙", "minor": "輕微困擾"}
_OUTCOME = {"completed": "完成", "not_completed": "未完成", "blocked_precondition": "條件不足", "execution_error": "執行錯誤",
            "interrupted": "中斷", "not_run": "未執行"}
# 成功條件都符合，但人設說自己沒做完；用詞與畫面相同（frontend logic/report.ts）
_DOUBTED = {"gave_up": ("條件符合，但人設說放棄", "說放棄"), "blocked": ("條件符合，但人設說卡住了", "說卡住了")}
# 能確定是測試工具或 AI 服務出錯的原因。其他執行錯誤（瀏覽器當掉、內容太長、AI 只看不操作、網站連不上、逾時）也可能是網站造成的。
_TOOL_REASONS = {"browser_tool_failed", "unsupported_interaction", "model_unavailable", "model_timeout", "model_auth_failed",
                 "model_quota_exceeded", "model_refused", "model_output_invalid", "storage_failed"}
_DEVICE = {"desktop": "網頁 1280×800", "mobile": "手機尺寸 390×844（不是真手機）"}
_STATUS = {"failed": "操作失敗", "rejected": "操作被攔下", "unknown": "已送出，但無法確認結果"}
_PROGRESS = {"progress": "有進展", "no_progress": "沒有進展", "indeterminate": "無法確認是否有進展"}
_DIRECTION = {"up": "上", "down": "下", "left": "左", "right": "右"}
_DESTINATION = {"back": "返回上一頁", "reload": "重新整理頁面", "start_page": "回到起始頁", "previous_tab": "回到上一個分頁"}
_BLOCKED = {"not_allowed": "不在可連線的範圍", "internal_address": "內部網路位址", "port_not_allowed": "不允許的連接埠"}

_STYLE = """
body{font-family:system-ui,"Noto Sans TC","Microsoft JhengHei",sans-serif;line-height:1.7;color:#222;background:#fff;max-width:960px;margin:0 auto;padding:24px}@media screen and (min-width:1600px){body{font-size:18px;max-width:1100px}}
h1,h3,figcaption{overflow-wrap:anywhere}h1{font-size:1.6rem}h2{font-size:1.25rem;border-bottom:1px solid #ddd;margin-top:32px;padding-bottom:4px}h3{font-size:1.05rem;margin-bottom:4px}
.flag{background:#fff2cc;border-left:4px solid #8a5a00;padding:8px 12px}.warn{border-left:4px solid #8a5a00;padding:4px 12px}.info{background:#eef4fb;border-left:4px solid #2b5f8a;padding:4px 12px}
.meta{color:#666;font-size:.9rem}.card{border:1px solid #ddd;border-radius:8px;padding:4px 16px;margin:12px 0;break-inside:avoid}
p,li,td,summary{overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ddd;padding:4px 8px;text-align:left;vertical-align:top}
figure{margin:16px 0;break-inside:avoid}figure.phone{max-width:320px}.screen{position:relative}.screen img{display:block;width:100%;height:auto;border:1px solid #ccc}
.mark{position:absolute;transform:translate(-50%,-50%);min-width:28px;height:28px;border-radius:14px;border:3px solid #c0392b;background:#fff;color:#c0392b;font-weight:700;text-align:center;line-height:22px;text-decoration:none}
@media screen and (max-width:600px){
.results,.results tbody,.results tr,.results td{display:block}.results thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.results tr{border:1px solid #ddd;border-radius:8px;padding:8px 12px;margin:12px 0}.results td{border:0;padding:0}
.results td:nth-child(-n+2){display:inline}.results td:nth-child(2)::before{content:"・"}.results td:nth-child(3){font-weight:700}}
.printflag{display:none}@media print{.printflag{display:block;position:fixed;top:0;right:0;z-index:1;background:#fff;padding:2px 6px;font-size:.75rem;color:#8a5a00}}
"""


def _e(value: object) -> str:
    """任何來自外部的文字進 HTML 前都經過這裡。控制字元（換行除外）拿掉。"""
    text = "".join(c for c in str(value) if c == "\n" or unicodedata.category(c) not in ("Cc", "Cf", "Cs"))
    return html.escape(text, quote=True)


def _name(value: str) -> str:
    """檔名用的專案名稱：路徑字元、控制字元與看不見的方向字元都拿掉。"""
    kept = "".join(c for c in value if unicodedata.category(c)[0] != "C" and c not in '\\/:*?"<>|')
    return " ".join(kept.split()).strip(". ")[:60].strip(". ")


def disposition(project: str, version: int) -> str:
    """Content-Disposition：舊瀏覽器拿固定的英文名，其他拿含專案名稱的 UTF-8 名稱。"""
    full = "_".join(x for x in ("AI模擬測試報告", _name(project), f"v{int(version)}") if x) + ".html"
    return f'attachment; filename="ai-test-report-v{int(version)}.html"; filename*=UTF-8\'\'{quote(full, safe="")}'


def _when(stamp: Optional[str]) -> str:
    try:
        at = datetime.fromisoformat((stamp or "").replace("Z", "+00:00"))
    except ValueError:
        return ""
    at = at if at.tzinfo else at.replace(tzinfo=timezone.utc)
    return at.astimezone(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M（台灣時間）")


def _action_text(a: Action) -> str:
    label = a.target.label if a.target else None
    name = f"「{label}」" if label else "沒有文字的項目"
    i = a.input
    if a.kind == "click":
        return f"{'連點兩下' if a.click and a.click.click_count == 2 else '點擊'}{name}"
    if a.kind == "type_text":
        return f"在{name}輸入文字（內容已隱藏）" if i.sensitive else f"在{name}輸入「{i.text}」" if i.text else f"在{name}輸入文字"
    if a.kind == "press_key":
        return f"按下 {i.key} 鍵" if i.key else "按下鍵盤按鍵"
    if a.kind == "scroll":
        return f"往{_DIRECTION[i.direction]}捲 {i.amount_px} px" if i.direction and i.amount_px else "捲動畫面"
    if a.kind == "hover":
        return f"把游標移到{name}"
    if a.kind == "select_option":
        return f"在{name}選「{i.option_label}」" if i.option_label else f"在{name}選擇選項"
    if a.kind == "navigate":
        return _DESTINATION.get(i.destination or "", "換頁")
    answer = {"accept": "在對話框按確定", "dismiss": "在對話框按取消"}.get(i.response or "", "回應對話框")
    return answer + ("（填入的內容已隱藏）" if i.sensitive else f"，填入「{i.text}」" if i.text else "")


def _percent(value: float, size: int) -> str:
    return f"{min(max(value / size * 100, 0), 100):.2f}%"


def _order(report: Report) -> list[str]:
    """放圖的先後：問題的證據、卡點圖的代表畫面、其餘。"""
    have = [x.id for x in report.evidence]
    first = [e for i in report.issues for e in i.evidence_ids] + [g.representative_evidence_id for g in report.chart.groups]
    return list(dict.fromkeys([e for e in first if e in set(have)] + have))


def render(project: str, report: Report, run: Run, image: Callable[[str], Optional[bytes]], limit: int = MAX_BYTES) -> bytes:
    """image(證據編號) → PNG 位元組或 None。放不下的截圖不放，並寫明少了幾張。"""
    order = _order(report)
    # 報告裡自己的圖號（不顯示內部編號），照「截圖」一節的擺放順序編；放圖的先後（order）是另一回事。
    shown = [g.representative_evidence_id for g in report.chart.groups] + [x.id for x in report.evidence]
    number = {e: n for n, e in enumerate(dict.fromkeys(e for e in shown if e in set(order)), 1)}
    text = _document(project, report, run, number, {}, len(order))
    left = limit - len(text.encode("utf-8")) - 4096                        # 4096：圖的外框文字與少圖說明
    pictures: dict[str, str] = {}
    for eid in order:
        data = image(eid)
        if not data or not data.startswith(_PNG):                          # 只認內容，不認檔名
            continue
        size = (len(data) + 2) // 3 * 4 + 200
        if size > left:
            continue
        pictures[eid] = "data:image/png;base64," + base64.b64encode(data).decode("ascii")
        left -= size
    page = _document(project, report, run, number, pictures, len(order) - len(pictures))
    # 受測版本自己的主機名帶著專案編號（<專案>-vN.localhost）；不論出現在哪一段文字都換掉。
    return re.sub(re.escape(run.project_id) + r"-v\d+\.localhost", "受測網站自己", page, flags=re.IGNORECASE).encode("utf-8")


def _document(project: str, report: Report, run: Run, number: Mapping[str, int], pictures: Mapping[str, str], missing: int) -> str:
    # 找不到名稱時，組報告的那一層會拿編號頂替；編號不給使用者看。
    people = {r.persona_id: r.persona_name if r.persona_name not in ("", r.persona_id) else "未知人設" for r in report.results}
    tasks = {r.task_id: r.task_name if r.task_name not in ("", r.task_id) else "未知任務" for r in report.results}
    issues = sorted(report.issues, key=lambda i: list(_SEVERITY).index(i.severity))
    index = {i.id: n for n, i in enumerate(issues, 1)}
    finished = sum(all(r.status == "finished" for r in report.results if r.persona_id == p) for p in people)
    unsure = [r for r in report.results if doubted(r.outcome, r.persona_claim)]
    out: list[str] = []
    add = out.append

    def shots(ids: list[str]) -> str:
        links = [f'<a href="#img-{number[e]}">圖 {number[e]}</a>' if e in pictures else f"圖 {number[e]}（沒有放進這個檔案）"
                 for e in dict.fromkeys(ids) if e in number]
        return "、".join(links)

    def figure(eid: str, caption: str, marks: str = "") -> None:
        phone = ' class="phone"' if report.viewport.width < 768 else ""
        add(f'<figure id="img-{number[eid]}"{phone}><div class="screen"><img src="{pictures[eid]}" alt="圖 {number[eid]}">{marks}</div>'
            f"<figcaption class=\"meta\">圖 {number[eid]}　{caption}</figcaption></figure>")

    add(f'<!doctype html>\n<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{CSP}">'
        f'<meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>AI 模擬測試報告：{_e(project)}</title><style>{_STYLE}</style></head><body>")
    add(f'<div class="printflag">{AI_NOTICE}</div><main><h1>AI 模擬測試報告：{_e(project)}</h1>')
    add(f'<p class="flag"><b>{AI_NOTICE}。</b>以下是 AI 扮演的使用者操作出來的結果：AI 觀察・待真人確認。{CHECK_NOTICE}。</p>')
    if run.demo:
        add('<p class="flag">示範模式：操作與判定由固定劇本產生，不是真的 AI 測試結果。</p>')
    meta = [f"測試的版本 v{report.target_version}", _DEVICE[report.device], f"{finished}／{len(people)} 位人設跑完", _when(run.started_at or run.created_at)]
    done = sum(r.outcome == "completed" for r in report.results)
    if not unsure:
        meta.append(f"完成 {done}")
    else:
        unit = "次" if len(people) < len(report.results) else "位"
        said = "、".join(f"{n} {unit}{word}" for claim, (_, word) in _DOUBTED.items() if (n := sum(r.persona_claim == claim for r in unsure)))
        meta.append(f"條件符合 {done}（其中 {said}）")
    add('<p class="meta">' + "　·　".join(_e(m) for m in meta if m) + "</p>")
    if report.stale:
        add('<div class="warn"><b>這份結果依舊版產生</b>' + "".join(f"<p>{_e(r.message)}</p>" for r in report.stale_reasons) + "</div>")
    if report.completeness == "partial":
        add(f'<p class="warn">這是部分結果：{finished}／{len(people)} 位跑完。</p>')
    if report.evidence_missing:
        add(f'<p class="warn">有 {report.evidence_missing} 張截圖沒有收進來，整理問題時也沒有看到。</p>')
    if missing:
        add(f'<p class="warn">有 {missing} 張截圖沒有放進這個檔案（超過大小上限或讀不到），請在系統裡看。</p>')
    if report.preview_ai_called:
        add('<div class="info"><b>這一輪內測沒有連 AI</b><p>原型裡用到 AI 的地方，不會有 AI 真的回答，可能顯示示範回答、提示訊息或空白。和這些地方有關的問題，可能是測試環境造成的，請自己打開原型確認。</p></div>')

    add("<h2>問題清單</h2>")
    if report.analysis.status != "completed":
        add(f'<p class="warn">問題還沒有整理完成。{_e(report.analysis.message or "")}</p>')
    else:
        if report.analysis.message:
            add(f'<div class="warn"><b>有些 AI 觀察沒有列為問題</b><p>{_e(report.analysis.message)}</p></div>')
        lost = sum(r.outcome not in (None, "completed") for r in report.results)      # 條件不足、執行出錯也算沒完成
        if not issues:
            add("<p>沒有可列出的問題。這不代表沒有卡點。</p>" if report.analysis.message else
                f"<p>沒有整理出問題，但有 {lost} 次任務沒有完成。這不代表沒有卡點。</p>" if lost else
                f"<p>沒有整理出問題，但有 {len(unsure)} 次任務人設說沒有做完。這不代表沒有卡點。</p>" if unsure else
                "<p>已跑完的部分沒有發現明顯卡點。</p>" if report.completeness == "partial" else "<p>這一輪沒有發現明顯卡點。</p>")
    for i in issues:
        add(f'<div class="card" id="issue-{index[i.id]}"><h3>{index[i.id]}. {_e(i.title)}（{_SEVERITY[i.severity]}）</h3>'
            f'<p class="meta">{len(i.affected_persona_ids)}／{len(people)} 位人設：{_e("、".join(people.get(p, "未知人設") for p in i.affected_persona_ids))}</p>'
            f"<p>{_e(i.observed_fact)}</p><p><b>影響：</b>{_e(i.impact)}</p>")
        note = getattr(i, "environment_note", None)      # 欄位併入契約前沒有
        if note:
            add(f'<p class="meta">{_e(note)}</p>')
        if i.possible_cause:
            add(f"<p><b>可能原因（推測）：</b>{_e(i.possible_cause)}</p>")
        add(f"<p><b>建議：</b>{_e(i.recommendation)}</p><p>證據：{shots(i.evidence_ids)}</p></div>")
    if report.observations:
        add("<h2>待驗證觀察</h2><ul>" + "".join(
            f"<li><b>{_e(o.title)}</b>：{_e(o.description)}（{_e(o.why_unverified.rstrip('。'))}；驗證方式：{_e(o.how_to_verify.rstrip('。'))}）</li>"
            for o in report.observations) + "</ul>")

    add('<h2>每位人設的任務結果</h2><table class="results"><thead><tr><th>人設</th><th>任務</th><th>結果</th><th>說明</th></tr></thead>')
    for r in report.results:
        outcome = r.outcome or ("interrupted" if r.status == "interrupted" else "not_run")
        title = _DOUBTED[r.persona_claim][0] if doubted(r.outcome, r.persona_claim) else _OUTCOME.get(outcome, "原因不明")
        fault = [] if outcome != "execution_error" else ["這是測試工具的問題，不是網站的問題" if r.reason_code in _TOOL_REASONS else "無法確定是網站還是測試工具造成"]
        notes = [r.message or ""] + fault + (["需要人工確認"] if r.needs_review else []) + [
            f"擋下外部連線 {b.host}:{b.port}（{_BLOCKED.get(b.reason, '被擋下')}，{b.count} 次）" for b in r.blocked_connections] + (["還有其他連線被擋下，沒有列出" if r.blocked_connections else "被擋下的連線沒有列出"] if r.blocked_connections_truncated else [])
        add(f"<tr><td>{_e(people[r.persona_id])}</td><td>{_e(tasks[r.task_id])}</td><td>{title}</td>"
            f"<td>{'<br>'.join(_e(n) for n in notes if n)}</td></tr>")
    add("</table>")

    add('<h2>操作步驟</h2><p class="meta">列印前請先展開要印的步驟。</p>')
    for r in report.results:
        steps = [a for a in report.actions if a.attempt_id == r.attempt_id]
        if not steps:
            continue
        add(f"<details><summary>{_e(people[r.persona_id])}・{_e(tasks[r.task_id])}（{len(steps)} 步）</summary><ol>")
        for a in steps:
            result = "，".join(x for x in (_STATUS.get(a.status), None if a.status == "rejected" else _PROGRESS[a.progress_result]) if x)
            seen = shots([x for x in (a.before_evidence_id, a.after_evidence_id) if x])
            said = f'<br><span class="meta">AI 自述：{_e(a.model_reason)}</span>' if a.model_reason else ""
            add(f"<li>{_e(_action_text(a))}（{result}）{'　' + seen if seen else ''}{said}</li>")
        add("</ol></details>")

    add("<h2>截圖</h2>")
    if report.chart.groups:
        if any(m.screen_group_id == g.screen_group_id for i in issues for m in i.markers for g in report.chart.groups):
            add('<p class="meta">卡點圈的數字是問題編號。</p>')
        elif issues:
            add('<p class="meta">這一輪的問題沒有對應的畫面位置，請看問題清單</p>')
    placed: set[str] = set()
    for g in report.chart.groups:
        eid = g.representative_evidence_id
        if eid not in pictures or eid in placed:
            continue
        marks = "".join(
            f'<a class="mark" href="#issue-{index[i.id]}" style="left:{_percent(m.point.x, g.viewport.width)};top:{_percent(m.point.y, g.viewport.height)}">{index[i.id]}</a>'
            for i in issues for m in i.markers if m.screen_group_id == g.screen_group_id)
        figure(eid, _e(" ".join(x for x in (g.page_title, g.page_key) if x)), marks)
        placed.add(eid)
    for e in sorted(report.evidence, key=lambda e: number[e.id]):
        if e.id in pictures and e.id not in placed:
            figure(e.id, _e(f"{people.get(e.persona_id, '未知人設')}・{tasks.get(e.task_id, '未知任務')}"))
            placed.add(e.id)
    add("</main></body></html>\n")
    return "".join(out)
