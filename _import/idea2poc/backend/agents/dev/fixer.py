"""task=fix: apply AcceptanceReport issues (owner=dev) to the POC source via an LLM-produced patch.

Flow: dev_issues() -> build_prompt() -> llm.complete() -> parse_patch() -> apply_patch() (returns undo info)
The caller (agent.build_poc) rebuilds; if the build fails it calls undo_patch() so a bad patch never ships.
Safety: patches may only touch src/generated/** (shared components in src/lib/** are read-only); pocrt.VersionStore.write_file blocks path escapes /
package.json / configs; the dependency allowlist runs again at build time (new npm imports are rejected).
"""
from __future__ import annotations
import json, re, sys
from collections import Counter
from pathlib import Path

_RT = Path(__file__).resolve().parents[3] / "poc-runtime"
if str(_RT) not in sys.path:
    sys.path.insert(0, str(_RT))
from pocrt.versions import src_ok                                          # noqa: E402

MAX_FILES = 8
MAX_FILE_CHARS = 60_000
CONTEXT_CHARS = 70_000
ALLOWED_PREFIX = "src/generated/"
SHARED_PREFIX = "src/lib/"       # shared components (ui.jsx, store.jsx): read-only for the LLM
FORBIDDEN = {"src/main.jsx"}

SYSTEM = """你是 #3 開發 Agent，負責修正 React＋Vite＋Tailwind 的 POC 原始碼。
規則（違反會被拒絕）：
1. 只能修改或新增 src/generated/ 底下的檔案。src/lib/（ui.jsx、store.jsx 等共用元件）是唯讀的，改了會被拒絕；src/main.jsx、package.json、設定檔、index.html 也不可改。
2. 不可新增任何 npm 套件；只能 import 已有的 react、react-dom、react-router-dom，以及專案內相對路徑。
3. 不可連外：不可 fetch／XHR 外部網址，不可引用外部圖片或字型；資料一律用 mock 假資料。
4. 只修驗收問題指出的地方，最小改動；不要重寫無關檔案。每個元件請保留既有的 data-testid。
5. 規格與驗收引用的文案（按鈕文字、標題、sample_text、驗收條件裡「」內的字串）不可刪除或改寫；要改的是行為，不是文案。違反會整個被拒絕。
   例外：<CustomPlaceholder …/> 是「此功能尚未實作」的占位，裡面的文字不受保護。驗收問題指到它時，把整個占位換成真的能操作的功能；
   不可只刪掉占位、換成固定文字、寫死的數字或按了沒作用的按鈕（驗收會實際操作，數字要跟著資料變；通過之前仍會標成「還沒做」）。真的做不到就保留占位。
6. 誠實：POC 只是前端加假資料。不可寫出或暗示它能聯網、爬取、即時更新、自動從任何機構取得資料；也不可寫死藥物交互作用、副作用、禁忌、劑量等醫療建議（違反整個檔案會被拒絕）。使用者要的功能若做不到，不要假裝：只做得到的部分，summary 以「沒做到：…，原因：…」開頭。
7. 回覆只能是一個 JSON 物件，不要 markdown：
   {"summary": "一句話說明改了什麼", "files": [{"path": "src/...", "content": "<整個檔案的新內容>"}]}
   files 最多 8 個，content 必須是完整檔案內容（不是 diff）。
模板事實（src/lib/ui.jsx）：
- 搜尋／篩選狀態只存在 <Page> 的子樹內（usePage() 回傳 {query, filters}）。頁面元件本體（例如 Page1 函式）在 <Page> 之外，在那裡呼叫 usePage／useFiltered 讀到的是空的預設值，不會隨搜尋變動。
- 要顯示「隨搜尋或篩選變動」的內容（例如筆數），請在 src/generated/components/ 新增一個子元件檔（例如 ResultCount.jsx：從 '../../lib/ui.jsx' 匯入 { useFiltered }，內部呼叫 useFiltered(collection) 取得套用搜尋與篩選後的列），再在頁面檔 import 並放進 <Page> 的 children。不要改 ui.jsx。
- 共用元件（VoiceInput、PhotoCapture、FormView、Navbar…）的行為不可為了湊驗收文字而更改：例如語音／拍照元件只負責填欄位，不可導頁；要顯示驗收要的文字，請在 src/generated/ 的頁面檔裡另外加 <Text> 或自己的小元件。
- src/lib/worktools.jsx 有兩個現成元件（頁面裡 import { Timer, GroupSummary } from '../../lib/worktools.jsx'；集合與欄位名稱照 src/generated/mock.json，不要自己重做一個）：
  · 計時：<Timer id="自訂且不重複" title="讀書計時" collection="sessions" field="minutes" unit="minutes" fields={[{name:'book',label:'書名',type:'select',required:true,options_from:{collection:'books',field:'title'}}]} startLabel="開始" stopLabel="結束" successText="已記下 {elapsed}" />
    按結束會在 collection 新增一筆，耗時寫進 field；unit 是 seconds、minutes 或 hours，要符合那一欄既有資料的單位。
  · 依群組加總、比較、算比值：<GroupSummary title="各書閱讀效率" groupBy="book" groupLabel="書名" columns={[{key:'pages',label:'頁數',collection:'logs',agg:'sum',field:'pages'},{key:'mins',label:'分鐘',collection:'sessions',agg:'sum',field:'minutes'},{key:'rate',label:'每小時頁數',ratio:{num:'pages',den:'mins',scale:60}}]} sort="rate" />
    agg 是 sum、count 或 avg；分組欄位名稱不同時那一欄另寫 group_by；數字依目前資料即時算。
- 頁面導覽列由 Navbar 依 src/generated/App.jsx 的路由表產生；新增頁面要同時加路由與導覽項目。主題色在 src/generated/theme.css（CSS 變數 --c-*）。"""


def _plain(x):
    if x is None or isinstance(x, (dict, list, str, int, float, bool)):
        return x
    for m in ("model_dump", "dict"):
        if hasattr(x, m):
            return getattr(x, m)()
    return vars(x)


def dev_issues(feedback) -> list[dict]:
    """Keep failed/unknown items that belong to dev (owner missing counts as dev: caller routed it to us)."""
    out = []
    for it in _plain(feedback) or []:
        it = _plain(it)
        if it.get("status", "fail") == "pass":
            continue
        if it.get("owner") in (None, "dev"):
            out.append(it)
    return out


def _context_files(root: Path) -> dict[str, str]:
    files, total = {}, 0
    cands = sorted((root / "src/generated").rglob("*")) + [root / "src/lib/store.jsx", root / "src/lib/ui.jsx"]
    for f in cands:
        if not f.is_file() or f.suffix not in {".jsx", ".js", ".json", ".css"}:
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if f.name == "mock.json" and len(txt) > 6000:
            txt = txt[:6000] + "\n…(截斷)"
        if total + len(txt) > CONTEXT_CHARS:
            continue                                     # ui.jsx alone is over the limit: what the model needs of the shared components is in SYSTEM
        files[str(f.relative_to(root))] = txt
        total += len(txt)
    return files


def build_prompt(root: Path, spec: dict, issues: list[dict]) -> str:
    pages = [{"name": p.get("name"), "route": p.get("route"), "maps_to_feature": p.get("maps_to_feature")}
             for p in spec.get("pages", [])]
    ctx = "\n\n".join(f"=== {p} ===\n{c}" for p, c in _context_files(root).items())
    user_fb = [i for i in issues if str(i.get("criterion_id", "")).startswith("USER-FB")]
    note = ("\n（criterion_id 為 USER-FB 的項目是使用者試用後的原話回饋，不是驗收條件編號；請依原話的意思修改，括號內「對應」是相關頁面。）\n"
            if user_fb else "")
    return (f"驗收未通過的項目（owner=dev，請修正）：{note}\n{json.dumps(issues, ensure_ascii=False, indent=2)}\n\n"
            f"DesignSpec 頁面摘要：\n{json.dumps(pages, ensure_ascii=False)}\n\n"
            f"目前原始碼：\n{ctx}\n\n請依規則回覆 JSON。")


def parse_patch(text: str) -> dict:
    t = re.sub(r"^```\w*\s*|\s*```$", "", (text or "").strip())
    start, end = t.find("{"), t.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("LLM 回覆不是 JSON")
    patch = json.loads(t[start:end + 1])
    files = patch.get("files")
    if not isinstance(files, list) or not files:
        raise ValueError("patch.files 為空")
    if len(files) > MAX_FILES:
        raise ValueError(f"patch 修改檔案過多（{len(files)} > {MAX_FILES}）")
    for f in files:
        if not isinstance(f, dict) or not isinstance(f.get("path"), str) or not isinstance(f.get("content"), str):
            raise ValueError("patch.files 格式錯誤")
        p = f["path"].replace("\\", "/")
        if p.startswith(SHARED_PREFIX):
            raise ValueError(f"不允許修改共用元件 {f['path']}（src/lib/ 唯讀）；請改為在 src/generated/ 底下修改頁面或新增自己的元件檔")
        if not p.startswith(ALLOWED_PREFIX) or ".." in p.split("/") or p in FORBIDDEN:
            raise ValueError(f"不允許修改：{f['path']}（只能改 src/generated/ 底下的檔案）")
        if not src_ok(p):
            raise ValueError(f"不允許的檔名：{f['path']}（只收 .js、.jsx、.css、.json，檔名用英數、底線、連字號）")
        if len(f["content"]) > MAX_FILE_CHARS:
            raise ValueError(f"檔案過大：{f['path']}")
        f["path"] = p
    return patch


class HonestyGuardError(ValueError):
    """The patch makes the POC claim a capability it does not have, or hard-codes medical advice."""


# Keyword / phrase rules, NOT a semantic judgement: they catch the common ways a model dresses a static page up as a live system.
# Known gaps are listed in poc-runtime/README.md (「誠實檢查」).
_CLAIM_RULES = [
    ("宣稱聯網／爬取／即時更新", re.compile(r"爬蟲|爬取|網路爬|聯網|連網|連線到網|即時更新|自動更新|即時同步|即時查詢|自動搜尋|crawl|scrap(?:e|ing)|web\s*search|real-?time|live\s*data|up-?to-?date\s+from", re.I)),
    ("宣稱自動從外部來源取得／帶入", re.compile(r"自動(?:從|由|向|到).{0,16}(?:取得|抓取|擷取|查詢|帶入|同步|蒐集|搜集)|從.{0,14}(?:資料庫|衛福部|食藥署|FDA|官方|醫院|網站|網路).{0,10}(?:取得|抓取|擷取|同步|查詢|蒐集|爬)|新增.{0,8}時會自動帶入|AI\s*(?:自動)?(?:聯網|上網|搜尋|查詢)")),
]
_MEDICAL_RULES = [
    ("寫死醫療建議（禁忌／交互作用／副作用／劑量）", re.compile(
        r"避免.{0,12}(?:同時|一起|併)?.{0,4}(?:食用|服用|使用|併用|攝取)|不(?:可|能|宜|建議).{0,8}(?:同時|一起|併).{0,4}(?:食用|服用|使用)|禁忌|交互作用|相互作用|藥物衝突"
        r"|(?:增加|提高|導致|造成|引起).{0,10}(?:出血|風險|副作用|過低|過高|不適)|降低(?:藥效|療效)|可能(?:導致|造成|引起).{0,12}(?:血壓|出血|心跳|過敏|不適)|劑量.{0,6}\d|每(?:日|天).{0,4}\d+\s*(?:mg|毫克|顆|錠)")),
]
_DEMO_WORDS = re.compile(r"示範|模擬|假資料|範例|僅供展示|不是真")


def check_honest(patch: dict) -> None:
    """Reject any patched file that claims a capability the POC does not have (it is a front end with fake data: no network, no crawling,
    no live updates) or that hard-codes medical advice. A line that says plainly that it is demo / simulated data is allowed for the
    capability rules (not for medical advice)."""
    hits: list[str] = []
    for f in patch["files"]:
        if not str(f["path"]).endswith((".jsx", ".js", ".tsx", ".ts", ".json", ".md", ".html")):
            continue
        for ln, line in enumerate(f["content"].splitlines(), 1):
            for why, rx in _CLAIM_RULES:
                m = rx.search(line)
                if m and not _DEMO_WORDS.search(line):
                    hits.append(f"{f['path']}:{ln} {why}：「{m.group(0)}」")
            for why, rx in _MEDICAL_RULES:
                m = rx.search(line)
                if m:
                    hits.append(f"{f['path']}:{ln} {why}：「{m.group(0)}」")
    if hits:
        raise HonestyGuardError(
            "不可讓 POC 宣稱它沒有的能力，也不可寫死醫療建議。POC 只是前端加假資料：不能聯網、不能爬取、不會即時更新、也不會從任何機構取得資料。"
            "若使用者要的是這類功能，請不要假裝做到：改成只做畫面上能真的做到的部分，並在回覆 summary 以「沒做到：…，原因：…」開頭照實說明。違規處：" + "；".join(hits[:6]))


class CopyGuardError(ValueError):
    """The patch deleted or rewrote wording that the spec or the acceptance report pins down."""


COPY_KEYS = {"label", "sample_text", "success_text", "retry_label", "retry_status", "submit_label", "success_message", "button_label",
             "save_label", "cta", "secondary_cta", "title", "subtitle", "placeholder", "text", "default_reply", "name", "purpose",
             "fail_text", "file_label", "shutter_label", "retake_label", "add_label", "replay_label", "stop_label"}
_QUOTED = re.compile(r"「([^」]{2,60})」|『([^』]{2,60})』|“([^”]{2,60})”|\"([^\"]{2,60})\"")


def _walk_copy(node, out: set, key=None):
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_copy(v, out, k)
    elif isinstance(node, list):
        for v in node:
            _walk_copy(v, out, key)
    elif isinstance(node, str) and key in COPY_KEYS:
        s = node.strip()
        if len(s) >= 2 and not s.startswith(("/", "#", "http")):
            out.add(s)


def protected_strings(spec: dict, issues: list[dict]) -> set[str]:
    """Wording that must survive a fix: copy the spec gives to components/pages, and strings the acceptance report quotes."""
    out: set[str] = set()
    for p in spec.get("pages") or []:
        _walk_copy({k: v for k, v in p.items()}, out)
    blob = json.dumps(issues, ensure_ascii=False)
    for m in _QUOTED.finditer(blob.replace('\\"', '"')):
        s = next(g for g in m.groups() if g).strip()
        if len(s) >= 2:
            out.add(s)
    return out


def _src_texts(root: Path) -> dict[str, str]:
    return {str(f.relative_to(root)): f.read_text(encoding="utf-8", errors="ignore")
            for f in (root / "src").rglob("*") if f.is_file() and f.suffix in {".jsx", ".js", ".json", ".css"}}


# the honest 「此功能尚未實作」 box, as codegen writes it: its words describe what is missing, they are not copy of the product
PLACEHOLDER = re.compile(r'<CustomPlaceholder\b(?:[^>"]|"(?:[^"\\]|\\.)*")*/>')
_NAME = re.compile(r'\bname=\{?("(?:[^"\\]|\\.)*")')
# something on the page that works or follows the data
_LIVE = re.compile(r"<(?:Timer|GroupSummary|FormView|ListView|CardGrid|Kpi|Chart|StatCards|ThresholdAlert|TagEditor|ActionButton|Detail|Cart|AiResult|VoiceInput|PhotoCapture|ExportDownload|Reminder)\b"
                   r"|\buse(?:Store|Filtered)\(|\bon(?:Click|Submit|Change)=")
_FIGURES = re.compile(r"<(?:Kpi|Chart|StatCards)\b")
_COMMENT = re.compile(r"/\*.*?\*/|^\s*//[^\n]*", re.S | re.M)
_DOES_NOTHING = re.compile(r"=\{\s*(?:(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>\s*(?:\{\s*;?\s*\}|null|undefined|void 0|\(\s*\))|undefined|null|(?:async\s+)?function\s*\w*\([^)]*\)\s*\{\s*\})\s*\}")
_WORDING = re.compile(r'\b(?:title|\w*[lL]abel|\w*Text|placeholder|className)=(?:"[^"]*"|\{"(?:[^"\\]|\\.)*"\})')


def _placeholders(text: str) -> list[str]:
    out = []
    for tag in PLACEHOLDER.findall(text):
        m = _NAME.search(tag)
        try:
            out.append(json.loads(m.group(1)) if m else "")
        except ValueError:
            out.append(m.group(1).strip('"'))
    return out


def _balanced(text: str, start: int, until: str) -> str:
    """From start to the first `until` outside braces and quotes: one opening tag, or one attribute value."""
    depth, quote, i = 0, "", start
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = ""
        elif ch in "\"'`":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if not quote and depth <= 0 and ch == until:
            return text[start:i + 1]
        i += 1
    return text[start:]


def _working(text: str) -> Counter:
    """What on the page works or follows the data. Figures typed into the source and handlers that do nothing are not counted;
    a new title or colour on something that was there already does not make it something new."""
    text, out = _COMMENT.sub("", text), Counter()
    for m in _LIVE.finditer(text):
        what = m.group(0)
        if what.startswith("<"):
            tag = _balanced(text, m.start(), ">")
            if _FIGURES.match(tag) and re.search(r"\bitems=\{\s*\[", tag) and "collection" not in tag:
                continue
            what = re.sub(r"\s+", " ", _WORDING.sub("", tag))
        elif what.startswith("on"):
            does = _balanced(text, m.end(), "}")
            if _DOES_NOTHING.fullmatch("=" + does):
                continue
            what += re.sub(r"\s+", " ", does)
        out[what] += 1
    return out


def _with_parts(page: str, files: dict[str, str]) -> str:
    """The source of a page and of the generated files it uses, however many files deep."""
    text, todo = page, {p: c for p, c in files.items() if "/pages/" not in p and not p.endswith("/App.jsx")}
    while True:
        used = [p for p in todo if re.search(r"[/\"']" + re.escape(Path(p).stem) + r"(?:\.jsx?)?[\"']", text)]
        if not used:
            return text
        text += "\n" + "\n".join(todo.pop(p) for p in sorted(used))


def filled_gaps(root: Path, generated: dict[str, str], pages: list[dict], gaps: list[dict]) -> list[dict]:
    """The gaps whose placeholder is no longer in the source of this version: [{**gap, route, live}].
    live = something that works or follows the data came in its place. That only means it can be tried: whether it does what
    was asked is for the acceptance run, and until that passed it is still reported as not done.
    live False = the box was taken away, or replaced by fixed text and numbers."""
    out = []
    code = {f.relative_to(root).as_posix(): f.read_text(encoding="utf-8", errors="ignore")
            for f in sorted((root / "src/generated").rglob("*")) if f.is_file() and f.suffix in {".jsx", ".js"}}
    before = {p: c for p, c in generated.items() if p.endswith((".jsx", ".js"))}
    for i, pg in enumerate(pages):
        rel = f"src/generated/pages/Page{i}.jsx"
        was, now = generated.get(rel, ""), code.get(rel)
        mine = [g for g in gaps if g.get("page") == pg.get("name")]
        if not mine or now is None:
            continue
        had, left = _placeholders(was), _placeholders(now)
        if set(left) - set(had) or "用占位頁取代" in now:           # the box is still there under another name, or the page fell back to a stub
            continue
        live = bool(_working(_with_parts(now, code)) - _working(_with_parts(was, before)))
        out += [{**g, "route": pg.get("route") or "/", "live": live} for g in mine if g.get("name") in had and g.get("name") not in left]
    return out


def _has(s: str, text: str) -> bool:
    """s occurs as a WHOLE string literal / JSX text node (so "找書" -> "找書頁" counts as a rewrite, "找書" inside a longer sentence is not protected)."""
    return (f'"{s}"' in text or json.dumps(s, ensure_ascii=False) in text or f"'{s}'" in text or f"`{s}`" in text
            or re.search(r">\s*" + re.escape(s) + r"\s*<", text) is not None or re.search(r"(?m)^\s*" + re.escape(s) + r"\s*$", text) is not None)


def check_copy_preserved(root: Path, spec: dict, issues: list[dict], patch: dict) -> None:
    """Reject a patch that makes protected wording disappear from the source (moving it to another file is fine).
    Changing behaviour (onClick, state, new elements) never trips this; renaming a button the spec labels does."""
    before = _src_texts(root)
    prot = protected_strings(spec, issues)
    new = {f["path"]: f["content"] for f in patch["files"]}
    lost: dict[str, str] = {}
    for path, content in new.items():
        old = before.get(path)
        if old is None:
            continue
        old, content = PLACEHOLDER.sub("", old), PLACEHOLDER.sub("", content)      # the same words on a real button or title stay protected
        for s in prot:
            if _has(s, old) and not _has(s, content):
                # moved elsewhere? (appears in another patched file that did not have it before)
                if not any(p2 != path and _has(s, c2) and not _has(s, before.get(p2, "")) for p2, c2 in new.items()):
                    lost.setdefault(s, path)
    lost = dict(sorted(lost.items()))
    if lost:
        raise CopyGuardError("不可刪除或改寫規格／驗收引用的文案：" + "；".join(f"「{s}」（原本在 {pth}）" for s, pth in list(lost.items())[:5])
                             + "。請保留這些原文，只改行為（例如 onClick、狀態、邏輯）或新增內容；若你認為文案本身有錯，請在 summary 說明但不要改掉。")


def apply_patch(store, info, patch: dict) -> dict[str, str | None]:
    """Write patch files; return undo map {path: old_content | None(=did not exist)}."""
    undo: dict[str, str | None] = {}
    try:
        for f in patch["files"]:
            target = info.path / f["path"]
            undo[f["path"]] = target.read_text(encoding="utf-8") if target.exists() else None
            store.write_file(info, f["path"], f["content"])
    except Exception:
        undo_patch(info, undo)
        raise
    return undo


def undo_patch(info, undo: dict[str, str | None]) -> None:
    for rel, old in undo.items():
        target = info.path / rel
        if old is None:
            target.unlink(missing_ok=True)
        else:
            target.write_text(old, encoding="utf-8")
