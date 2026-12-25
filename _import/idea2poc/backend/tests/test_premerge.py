"""合併前的四項：匯入預設關閉、成果包不帶外部檔案、改版不沿用舊版的建置設定、壞資料不拖垮清單。"""
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import bundle, db, deliverable
from backend.app.main import app
from backend.tests.test_bundle import ZIP, _delivered, _env, _seed_files  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt import sandbox, versions  # noqa: E402

DEMO = Path(bundle.__file__).parents[1] / "demo_bundles"


# ---------------------------------------------------------------- 匯入預設關閉
@pytest.mark.parametrize("value", [None, "", "0", "true", "yes"])
def test_import_is_off_unless_switched_on(monkeypatch, value):
    monkeypatch.delenv("IDEA2POC_ALLOW_IMPORT") if value is None else monkeypatch.setenv("IDEA2POC_ALLOW_IMPORT", value)
    monkeypatch.setattr("starlette.requests.Request.body", lambda self: pytest.fail("關閉時不可以讀內容"))
    with TestClient(app) as c:
        for body, q in ((b"PK", ""), ((DEMO / "textbook.i2p.zip").read_bytes(), "?force=true"), (b"x" * 10, "?new_id=true")):
            r = c.post(f"/api/projects/import{q}", content=body, headers=ZIP)
            assert r.status_code == 403 and r.json()["detail"]["code"] == "import_disabled"


def test_the_command_line_only_loads_the_shipped_demo(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("IDEA2POC_ALLOW_IMPORT")
    assert {p.name for p in DEMO.glob("*.zip")} == set(bundle.DEMO_SHA256.values())
    for f in DEMO.glob("*.zip"):
        assert bundle._main(["import", str(f)]) == 0
        changed = tmp_path / f.name                                    # 同檔名、多一個位元組
        changed.write_bytes(f.read_bytes() + b"\0")
        assert bundle._main(["import", "--force", str(changed)]) == 1
    assert bundle.IMPORT_OFF in capsys.readouterr().err
    with TestClient(app) as c:
        p = c.get("/api/projects").json()
        assert len(p) == 1 and c.get(f"/api/projects/{p[0]['id']}/full").status_code == 200


# ---------------------------------------------------------------- 成果包只收自己的截圖
def test_the_deliverable_never_packs_files_from_elsewhere(tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET")
    with TestClient(app) as c:
        pid = _delivered(c)
        _seed_files(tmp_path, pid)
        other = tmp_path / "acc" / "prj_other"
        other.mkdir(parents=True)
        (other / "s.png").write_text("TOP-SECRET")
        base = f"/api/projects/{pid}/evidence/"
        bad = [str(secret), secret.as_posix(), f"{base}../../secret.txt", f"{base}../prj_other/s.png", f"{base}{secret}", "/api/projects/prj_other/evidence/s.png", "file://" + secret.as_posix(), base + "a" * 5000, base + "a\0b", 5, ["x"], {"a": 1}]
        ar = db.get_artifact(pid, "acceptance_report")
        row = ar["results"][0]
        ar["results"] = [{**row, "criterion_id": "../../../C:\\evil", "evidence_screenshot": e} for e in (*bad, f"{base}v1/AC-1/s.png")]
        db.save_artifact(pid, "acceptance_report", ar, "research")
        z = zipfile.ZipFile(io.BytesIO(deliverable.build(pid)[0]))
        assert not any(b"TOP-SECRET" in z.read(n) for n in z.namelist())
        assert [n.split("/screenshots/")[1] for n in z.namelist() if "/screenshots/" in n] == ["Cevil_s.png"]


# ---------------------------------------------------------------- 改版不沿用舊版的建置設定
@pytest.fixture
def store(tmp_path):
    s = versions.VersionStore(tmp_path / "v")
    s.create("p")
    return s


EVIL = "throw new Error('ran')"


def test_a_fix_round_keeps_the_work_but_not_the_build_settings(store, tmp_path):
    old = store.get("p", "v1").path
    store.write_file(store.get("p", "v1"), "src/generated/pages/Page0.jsx", "修好的頁面")
    (old / "index.html").write_text("<title>我的產品</title>", "utf-8")
    (old / "public/assets/tts").mkdir(parents=True)
    (old / "public/assets/tts/manifest.json").write_text("{}")
    (old / "public/assets/tts/a.wav").write_bytes(b"RIFF")                 # 預錄的朗讀語音不能在修正輪弄丟
    (old / "public/data").mkdir()
    (old / "public/data/lookup_data.json").write_text("[]")               # 上網查到的資料
    names = ["public/data/x.json", "vite.config.js", "tailwind.config.js", "postcss.config.js", "package.json", "vite.config.ts", ".postcssrc.cjs", ".env", ".npmrc", "public/evil.html", "extra/x.js", "public/assets/evil.html", "public/assets/x.js", "public/assets/x.svg"]
    for n in names:
        (old / n).parent.mkdir(exist_ok=True)
        (old / n).write_text(EVIL, "utf-8")
    new = store.create("p", copy_from="v1").path
    assert (new / "src/generated/pages/Page0.jsx").read_text("utf-8") == "修好的頁面"
    assert "<title>我的產品</title>" in (new / "index.html").read_text("utf-8") and {p.name for p in (new / "public/assets/tts").iterdir()} == {"a.wav", "manifest.json"}
    assert [p.name for p in (new / "public/data").iterdir()] == ["lookup_data.json"]
    for n in names:
        tpl = versions.TEMPLATE / n
        assert (new / n).read_bytes() == tpl.read_bytes() if tpl.exists() else not (new / n).exists(), n
    assert (new / "src/lib/ui.jsx").exists()


def test_links_in_an_old_version_are_not_followed(store, tmp_path):
    (tmp_path / "secret").mkdir()
    (tmp_path / "secret/key.txt").write_text("k")
    old = store.get("p", "v1").path
    (old / "src/link").symlink_to(tmp_path / "secret", target_is_directory=True)
    (old / "src/key.js").symlink_to(tmp_path / "secret/key.txt")
    (old / "index.html").unlink()
    (old / "index.html").symlink_to(tmp_path / "secret/key.txt")
    new = store.create("p", copy_from="v1").path
    assert not (new / "src/link").exists() and not (new / "src/key.js").exists() and (new / "index.html").read_text("utf-8") != "k"


@pytest.mark.parametrize("rel", ["public/data/x.json", "public/data/lookup_data.json/x.js", "vite.config.js", "vite.config.ts", "tailwind.config.js", ".postcssrc.cjs", "package.json", ".env", "public/x.html", "public/assets/x.js", "public/assets/../../vite.config.js", "src/../vite.config.js", "node_modules/a.js", "../x.js"])
def test_generated_files_stay_out_of_the_build_settings(store, rel):
    with pytest.raises(ValueError):
        store.write_file(store.get("p", "v1"), rel, EVIL)


BAD_NAMES = ["src/generated/.browserslistrc", "src/generated/node_modules/browserslist-config-x/index.js", "src/Node_Modules/x/i.js", "src/generated/dist/i.css",
             "src/generated/x.txt", "src/generated/x", "src/generated/e.cjs", "src/generated/a.svg", "src/tailwind.config.js", "src/generated/Tailwind.Config.JS",
             "src/package.json", "src/tsconfig.json", "src/generated/a.js:evil", "src/generated/a.js.", "src/generated/.a/b.js", "SRC/a.js", "src/..\\vite.config.js"]


@pytest.mark.parametrize("rel", BAD_NAMES)
def test_only_plain_source_files_can_be_written(store, rel):
    with pytest.raises(ValueError):
        store.write_file(store.get("p", "v1"), rel, "x")


@pytest.mark.parametrize("rel", BAD_NAMES[:12])
def test_a_file_an_older_version_left_behind_stops_the_build_and_is_not_copied(store, monkeypatch, rel):
    monkeypatch.setattr(sandbox, "_run", lambda *a, **k: pytest.fail("不可以開始建置"))
    info = store.get("p", "v1")
    (info.path / rel).parent.mkdir(parents=True, exist_ok=True)
    (info.path / rel).write_text("x", "utf-8")
    assert sandbox.build_workspace(info).fatal
    new = store.create("p", copy_from="v1")
    assert not (new.path / rel).exists()
    sandbox.check_sources(new)


@pytest.mark.parametrize("rel,text", [
    ("a.js", "import a from '../../../other.txt?raw'"), ("a.js", "import a from '/etc/passwd'"), ("a.js", "import a from '../\\u002e\\u002e/../x.js'"),
    ("a.js", "import a from 'react/../../../../x.js'"), ("a.js", "const a = import(`../../../x.js`)"), ("a.js", "import.meta.glob('../../../*', {as:'raw'})"),
    ("a.js", "new URL('../../../x', import.meta.url)"), ("a.css", "@import '../../../x.css';"), ("a.css", "@import url(../../../x.css);"), ("a.css", "@import './b.js';"),
    ("a.css", "@import 'data:text/css,@config';"), ("a.css", ".a{background:url(../../../../x.png)}"), ("a.css", ".a{background:url( '/etc/passwd' )}"),
    ("a.css", "@import/**/'../../../x.css';"), ("a.css", ".a{background:image-set('../../../x.png' 1x)}"),
    ("A.jsx", "export default () => <p className=\"bg-[url('../../../x.png')]\">x</p>")])
def test_references_stay_inside_the_version(store, monkeypatch, rel, text):
    monkeypatch.setattr(sandbox, "_run", lambda *a, **k: pytest.fail("不可以開始建置"))
    info = store.get("p", "v1")
    store.write_file(info, f"src/generated/{rel}", text)
    r = sandbox.build_workspace(info)
    assert r.fatal and rel in r.log


def _ready(store):
    info = store.get("p", "v1")
    for rel, text in {"App.jsx": "import React from 'react'\nexport default () => <p>hi</p>", "theme.css": ":root{--c-ink:#000}", "mock.json": "{}"}.items():
        store.write_file(info, f"src/generated/{rel}", text)
    return info


def test_a_normal_version_builds_and_the_build_itself_refuses_outside_files(store, monkeypatch, tmp_path):
    """真的跑 vite。第二段略過文字檢查，確認建置設定那一道自己也擋得住。"""
    info = _ready(store)
    r = sandbox.build_workspace(info)
    assert r.ok, r.log
    (tmp_path / "secret.txt").write_text("CANARY-88")
    (info.path / "src/generated/App.jsx").write_text(f"import s from '{tmp_path}/secret.txt?raw'\nexport default () => s", "utf-8")
    monkeypatch.setattr(sandbox, "check_dependencies", lambda i: None)
    r = sandbox.build_workspace(info)
    assert not r.ok and "outside this version" in r.log


def test_the_page_keeps_its_title_and_speech_but_nothing_else(store):
    info = store.get("p", "v1")
    page = info.path / "index.html"
    page.write_text(versions.index_html("<title>我的產品</title>").replace("</head>", '<meta name="tts-manifest" content="x"><script src="/etc/passwd"></script></head>'), "utf-8")
    with pytest.raises(sandbox.DependencyViolation):
        sandbox.check_sources(info)
    new = store.create("p", copy_from="v1")
    text = (new.path / "index.html").read_text("utf-8")
    assert "<title>我的產品</title>" in text and "assets/tts/manifest.json" in text and "/etc/passwd" not in text
    sandbox.check_sources(new)


def test_the_browser_list_is_fixed():
    assert sandbox._clean_env()["BROWSERSLIST"] == "defaults"


@pytest.mark.parametrize("rel,text", [
    ("src/generated/theme.css", "@config '../../evil.js';"), ("src/generated/a.css", ".a{}\n@CONFIG \"/tmp/x.cjs\";"), ("src/generated/b.css", "@plugin './p.js';"),
    ("src/generated/c.css", "@config/**/'./x.js';"), ("src/generated/D.jsx", "const s = `@config './x.js'`")])
def test_css_that_runs_a_file_is_refused_before_building(store, monkeypatch, rel, text):
    monkeypatch.setattr(sandbox, "_run", lambda *a, **k: pytest.fail("不可以開始建置"))
    info = store.get("p", "v1")
    store.write_file(info, rel, text)
    r = sandbox.build_workspace(info)
    assert not r.ok and r.fatal and "@config" in r.log and rel in r.log


def test_the_template_and_ordinary_text_still_pass(store):
    info = store.get("p", "v1")
    store.write_file(info, "src/generated/A.jsx", "export default () => <p>寄到 me@config.tw，或看 @plugin 說明</p>")
    store.write_file(info, "src/generated/a.css", "@media (min-width: 1px) { .a { color: red } }\n@keyframes x { from { top: 0 } }")
    sandbox.check_dependencies(info)


# ---------------------------------------------------------------- 壞資料只影響那一筆
@pytest.mark.parametrize("col,value", [("options", "{壞"), ("waiting_for", "[1]"), ("stage", "不存在的階段"), ("round", "NaN-row"), ("status", None)])
def test_one_broken_project_does_not_hide_the_others(col, value):
    with TestClient(app) as c:
        good, bad = (c.post("/api/projects?wait=true", json={"idea": i}).json()["id"] for i in ("好的", "壞的"))
        with db.conn() as con:
            con.execute(f"UPDATE projects SET {col}=? WHERE id=?", (float("inf") if value == "NaN-row" else value, bad))
        r = c.get("/api/projects")
        assert r.status_code == 200
        items = {p["id"]: p for p in r.json()}
        assert set(items) == {good, bad} and items[good]["error"] is None
        if col != "status":
            assert items[bad]["status"] == "failed" and "資料有問題" in items[bad]["error"] and items[bad].keys() == items[good].keys()
        json.dumps(items, allow_nan=False)
        for u in ("", "/full"):
            r = c.get(f"/api/projects/{bad}{u}")
            assert r.status_code == 200 or r.json()["detail"]["code"] == "project_unreadable", r.text
    with TestClient(app) as c:                                          # 重新啟動也要開得起來
        assert c.get(f"/api/projects/{good}").status_code == 200
