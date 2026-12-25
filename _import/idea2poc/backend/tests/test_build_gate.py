"""建置只能讀這一版自己的原始碼：真的跑 vite，並略過開始前的文字檢查，確認建置本身就擋得住。案例來自獨立稽核。"""
import base64
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt import sandbox, versions  # noqa: E402

SECRET = "CANARY-77"
APP = "export default () => <p>hi</p>"
RUN = "require('node:fs').mkdirSync('%s',{recursive:true});module.exports={content:[]}"


def cls(name):
    return {"App.jsx": f'export default () => <p className="{name}">x</p>'}


CSS = {
    "config": {"theme.css": "@config './e.js';"}, "config-comment": {"theme.css": "@config/**/'./e.js';"}, "plugin": {"theme.css": "@plugin './e.js';"},
    "import-one-slash": {"theme.css": "@import 'http:/../x.json';", "x.json": "@config './e.js';"},
    "import-quote": {"theme.css": "@import \"./ok.css'/../x.json\";", "ok.css": "", "x.json": "@config './e.js';"},
    "import-space": {"theme.css": "@import \"./ok.css /../x.json\";", "ok.css": "", "x.json": "@config './e.js';"},
    "import-paren": {"theme.css": "@import \"./ok.css)/../x.json\";", "ok.css": "", "x.json": "@config './e.js';"},
    "import-package": {"theme.css": "@import 'tailwindcss/base.css';"},
    "import-outside": {"theme.css": "@import '../../../other.css';"}, "import-outside-comment": {"theme.css": "@import/**/'../../../other.css';"},
    "url": {"theme.css": ".a{background:url(../../../other.png)}"}, "url-image": {"theme.css": ".a{background:url(image/../../../../other.png)}"},
    "url-one-slash": {"theme.css": ".a{background:url('http:/../../../../other.png')}"}, "url-hash": {"theme.css": ".a{background:url('./#/../../../../other.png')}"},
    "url-from-root": {"theme.css": ".a{background:url('/src/../../other.png')}"}, "url-comment": {"theme.css": ".a{background:url(/**/'../../../other.png')}"},
    "url-variable": {"theme.css": ".a{--x:url(../../../other.png)}"}, "image-set": {"theme.css": ".a{background:image-set('../../../other.png' 1x)}"},
    "image-set-type": {"theme.css": ".a{background:image-set('image/../../../../other.png' 1x)}"},
    "class-image": cls("bg-[url('image/../../../other.png')]"), "class-one-slash": cls("bg-[url('http:/../../../other.png')]"),
    "class-nested": cls("bg-[var(--x,[a]),url('../../other.png')]"), "class-property": cls("[background:url('../../other.png')]"),
    "class-content": cls("before:content-[url('../../other.png')]"), "class-image-set": cls("bg-[image-set('../../other.png'_1x)]"), "class-list": cls("list-[url('../../other.png')]"),
    "apply": {"theme.css": ".a{@apply bg-[url('image/../../../other.png')]}"},
}
JS = {
    "css-from-json": {"App.jsx": "import t from/**/'./x.json?lang.css';\n" + APP, "x.json": "@config './e.js';"},
    "css-from-js": {"App.jsx": "import(/* a */'./x.js?lang.css');\n" + APP, "x.js": "@config/**/'./e.js';"},
    "css-from-js-url": {"App.jsx": "import/**/'./y.js?lang.css';\n" + APP, "y.js": ".a{background:url(../../../other.png)}"},
    "raw": {"App.jsx": "import t from/**/'../../../other.txt?raw'; window.q=t;\n" + APP}, "inline": {"App.jsx": "import t from/**/'../../../other.png?inline'; window.q=t;\n" + APP},
    "fs": {"App.jsx": "import t from/**/'/@fs{OUT}?raw'; window.q=t;\n" + APP}, "node": {"App.jsx": "import t from 'node:fs'; window.q=t;\n" + APP},
    "worker": {"App.jsx": "import W from './w.js?worker&inline'; new W();\n" + APP, "w.js": "import t from '../../../other.txt?raw'; self.q=t"},
    "transitive": {"App.jsx": "import t from 'scheduler'; window.q=t;\n" + APP},
    "glob": {"App.jsx": "const g=import.meta/**/.glob('../../../*',{as:'raw',eager:true}); window.q=g;\n" + APP},
    "new-url": {"App.jsx": "window.q=new URL('../../../other.png',import/**/.meta.url).href;\n" + APP},
    "variable": {"App.jsx": "const a='x'; import(/**/`./../../../${a}.js`);\n" + APP}
}
MISSING = {       # 工具自己就找不到檔案而停下
    "import-data": {"theme.css": "@import url('data:text/css,@config');"}, "jsx-source": {"App.jsx": "/** @jsxImportSource ../../../zz */\n" + APP},
}
HARMLESS = {      # 建置會成功，但不會讀到外面、也不會執行
    "import-remote": {"theme.css": "@import 'https://example.invalid/x.css';"},
    "modules-composes": {"App.jsx": "import t from './m.module.css'; window.q=t;\n" + APP, "m.module.css": ".a{composes: canary from '../../../other.css'}"},
    "modules-value": {"App.jsx": "import t from './m.module.css'; window.q=t;\n" + APP, "m.module.css": "@value zz from '../../../other.css'; .a{color:zz}"},
    "source-map": {"theme.css": ".a{color:red}\n/*# sourceMappingURL=../../../other.txt */"},
    "class-variant-import": cls("[@import_'../../other.css']:flex"), "class-variant-config": cls("[@config_'./e.js']:flex"),
}


def build(tmp_path, files):
    store = versions.VersionStore(tmp_path / "v")
    info = store.create("p")
    out, ran = tmp_path / "v/p/other.txt", tmp_path / "RAN"
    out.write_text(SECRET)
    (tmp_path / "v/p/other.png").write_text(SECRET + "x" * 50)
    (tmp_path / "v/p/other.css").write_text(f".canary{{color:{SECRET}}}\n@value zz: {SECRET};")
    for rel, text in {"App.jsx": APP, "theme.css": ":root{--c-ink:#000}", "mock.json": "{}", "e.js": RUN % ran, **files}.items():
        store.write_file(info, f"src/generated/{rel}", text.replace("{OUT}", str(out)))
    r = sandbox.build_workspace(info)
    made = b"".join(p.read_bytes() for p in info.dist.rglob("*") if p.is_file()) if info.dist.exists() else b""
    assert not ran.exists(), "執行了產生出來的檔案"
    assert SECRET.encode() not in made and base64.b64encode(SECRET.encode()) not in made and SECRET not in r.log
    return r


@pytest.mark.parametrize("files", [*CSS.values(), *JS.values()], ids=[*CSS, *(f"js-{k}" for k in JS)])
def test_the_build_itself_stops(tmp_path, monkeypatch, files):
    monkeypatch.setattr(sandbox, "check_dependencies", lambda i: None)
    r = build(tmp_path, files)
    assert not r.ok and r.fatal and "BUILD GATE:" in r.log, r.log


@pytest.mark.parametrize("files", MISSING.values(), ids=MISSING)
def test_references_the_tools_cannot_open_stop_too(tmp_path, monkeypatch, files):
    monkeypatch.setattr(sandbox, "check_dependencies", lambda i: None)
    assert not build(tmp_path, files).ok


@pytest.mark.parametrize("files", HARMLESS.values(), ids=HARMLESS)
def test_nothing_from_outside_ends_up_in_the_page(tmp_path, monkeypatch, files):
    monkeypatch.setattr(sandbox, "check_dependencies", lambda i: None)
    build(tmp_path, files)


@pytest.mark.parametrize("files", [
    {"App.jsx": "// 資料來自 store，values come from `useStore`\n/* import 'x' */\n" + APP}, {"App.jsx": "export default () => <p>Message from \"Amy\"，取自 from 'a..b' 的說明</p>"},
    {"App.jsx": "const d=import.meta.env.DEV, u='https://a.b/c'; window.q=[d,u];\n" + APP}, cls("bg-[url('https://a.b/x.png')]"),
    {"App.jsx": "import { Link } from 'react-router-dom';\nimport React, { useState } from 'react';\nimport './more.css';\nwindow.q=[Link,useState];\n" + APP, "more.css": ".a{background:url(data:image/gif;base64,R0lGODlhAQABAAAAACw=)}"}],
    ids=["comments", "copy", "env", "remote-url", "imports"])
def test_ordinary_pages_build(tmp_path, files):
    r = build(tmp_path, files)
    assert r.ok, r.log


def test_the_delivered_source_opens_in_development_mode(tmp_path):
    """收到成果包的人照說明跑 npx vite。"""
    info = versions.VersionStore(tmp_path / "v").create("p")
    for rel, text in {"App.jsx": APP, "theme.css": ":root{--c-ink:#000}", "mock.json": "{}"}.items():
        (info.path / "src/generated").mkdir(exist_ok=True)
        (info.path / "src/generated" / rel).write_text(text, "utf-8")
    (info.path / "node_modules").symlink_to(sandbox.ensure_deps(), target_is_directory=True)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    p = subprocess.Popen(["node", "node_modules/vite/bin/vite.js", "--host", "127.0.0.1", "--port", str(port), "--strictPort"], cwd=info.path, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        def get(path):
            for _ in range(100):
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=20) as r:
                        return r.status, r.read().decode()
                except urllib.error.HTTPError as e:
                    return e.code, e.read().decode()
                except OSError:
                    time.sleep(0.2)
            pytest.fail("開發伺服器沒有啟動")
        assert get("/")[0] == 200
        hot = False
        for path in ("/src/main.jsx", "/src/generated/App.jsx", "/src/lib/ui.jsx", "/src/index.css"):
            status, text = get(path)
            assert status == 200, (path, text[:500])
            hot |= "import.meta.hot" in text
        assert hot                      # 真的走過熱更新，這個測試才有意義
    finally:
        p.kill()
        p.wait()


@pytest.mark.parametrize("name", ["demo", "coffee", "fake", "medphoto", "petsitting", "remind", "tools", "translate", "voice"])
def test_every_example_builds(tmp_path, name):
    from backend.agents.dev import agent
    spec = json.loads((versions.TEMPLATE.parent / f"fixtures/{name}_design_spec.json").read_text("utf-8"))
    b = agent.build_poc(spec, project_id="p", store=versions.VersionStore(tmp_path / "v"), serve=False)
    assert b["status"] == "success", b["build_log"][-600:]


def test_recorded_speech_builds_and_survives_a_fix_round(tmp_path, monkeypatch):
    from backend.agents.dev import agent
    from pocrt import tts

    def speak(texts, engine, public, time_limit=0, lang="zh"):
        d = Path(public) / "assets/tts"
        d.mkdir(parents=True, exist_ok=True)
        (d / "a.wav").write_bytes(b"RIFF0000WAVE")
        (d / "manifest.json").write_text("{}")
        return tts.TtsResult(files={t: "assets/tts/a.wav" for t in texts})
    monkeypatch.setattr(tts, "reply_texts", lambda s, lang="zh": ["你好"])
    monkeypatch.setattr(agent.tts, "synthesize", speak)
    spec, store = json.loads((versions.TEMPLATE.parent / "fixtures/voice_design_spec.json").read_text("utf-8")), versions.VersionStore(tmp_path / "v")
    b = agent.build_poc(spec, project_id="p", store=store, serve=False)
    assert b["status"] == "success" and "tts-manifest" in (Path(b["source_path"]) / "index.html").read_text("utf-8"), b["build_log"][-600:]
    new = store.create("p", copy_from="v1")
    assert sandbox.build_workspace(new).ok and (new.dist / "assets/tts/a.wav").exists()
