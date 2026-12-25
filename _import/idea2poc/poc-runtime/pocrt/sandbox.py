"""Sandboxed build.

Isolation level (POC): generated code is only *built* (vite bundles it; it is never executed in
Python/Node on the host). The build subprocess gets a scrubbed env (no API keys), cwd confined to
the version workspace, a wall-clock timeout and output cap. Real container isolation = future work.
"""
from __future__ import annotations
import hashlib, json, os, re, shutil, subprocess, time
from dataclasses import dataclass
from pathlib import Path
from .paths import DEPS_DIR, TEMPLATE
from .versions import VersionInfo, index_html, src_ok

_ENV_KEEP = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SHELL")


def _clean_env() -> dict:
    env = {k: os.environ[k] for k in _ENV_KEEP if k in os.environ}
    env.update(CI="1", NODE_ENV="production", npm_config_update_notifier="false",
               npm_config_audit="false", npm_config_fund="false",
               BROWSERSLIST="defaults")          # otherwise autoprefixer looks for .browserslistrc next to every css file and may load code from it
    return env


def _run(cmd, cwd, timeout):
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, env=_clean_env(), capture_output=True, text=True, timeout=timeout)
        out, code = (p.stdout or "") + (p.stderr or ""), p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = f"TIMEOUT after {timeout}s\n{(e.stdout or b'')[-2000:]}", 124
    return code, out[-12000:], time.time() - t


def ensure_deps() -> Path:
    """Install template deps once into poc-runtime/.deps; reinstall only when template/package.json changes."""
    DEPS_DIR.mkdir(exist_ok=True)
    pkg = TEMPLATE / "package.json"
    h = hashlib.sha256(pkg.read_bytes()).hexdigest()
    stamp = DEPS_DIR / ".pkg.sha"
    if (DEPS_DIR / "node_modules").exists() and stamp.exists() and stamp.read_text() == h:
        return DEPS_DIR / "node_modules"
    shutil.copy(pkg, DEPS_DIR / "package.json")
    code, out, _ = _run(["npm", "install", "--include=dev", "--no-audit", "--no-fund"], DEPS_DIR, 600)
    if code:
        raise RuntimeError("npm install failed:\n" + out)
    stamp.write_text(h)
    return DEPS_DIR / "node_modules"


_BUILD_CONFIG = {"vite.config.js", "tailwind.config.js", "postcss.config.js"}       # in the workspace root only, always the template's


class DependencyViolation(Exception):
    """Generated code tried to add/use an npm package that is not in the template."""


# (?<!['"]) : a JSON key such as "from": "category" in the spec data is not an import
_IMPORT_RE = re.compile(r"""(?:(?<!['"])\bfrom\s*|(?<!['"])\bimport\s*\(?\s*|(?<!['"])\brequire\s*\(\s*)(['"`])([^'"`\n]+)\1""")
_SRC_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".css", ".html"}


_CSS_EXT = {".css", ".pcss", ".postcss", ".sss", ".scss", ".sass", ".less", ".styl", ".stylus"}
_STYLE_TAG = re.compile(r"<style\b[^>]*>(.*?)(?:</style|\Z)", re.I | re.S)
_LOADS_CODE = re.compile(r"@(config|plugin)\b", re.I)                      # Tailwind runs the named file on this machine during the build
_LOADS_CODE_JS = re.compile(r"@(config|plugin)\s*\\?['\"`]", re.I)        # css text inside a script; a bare "@config" in copy is fine


def css_that_loads_code(info: VersionInfo) -> list[str]:
    bad = []
    for f in info.path.rglob("*"):
        rel = f.relative_to(info.path)
        if not f.is_file() or f.suffix.lower() not in _SRC_EXT | _CSS_EXT or rel.parts[0] in {"node_modules", "dist"} or rel.as_posix() in _BUILD_CONFIG:
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        if f.suffix.lower() in _CSS_EXT:
            hit = _LOADS_CODE.search(text)
        else:
            hit = _LOADS_CODE_JS.search(text) or any(_LOADS_CODE.search(s) for s in _STYLE_TAG.findall(text))
        if hit:
            bad.append(rel.as_posix())
    return sorted(bad)


_CSS_COMMENT = re.compile(r"/\*.*?\*/", re.S)
_CSS_IMPORT = re.compile(r"@import\s*(?:url\(\s*)?['\"]?([^'\"\s);]*)", re.I)
_CSS_URL = re.compile(r"\burl\(\s*(['\"]?)(.*?)\1\s*\)", re.I | re.S)
_IMAGE_SET = re.compile(r"image-set\([^;{}]*", re.I)
_TW_VALUE = re.compile(r"\[[^\]\s]*(?:url|image-set)\([^\]]*", re.I)          # class="bg-[url(...)]": Tailwind turns it into css
_META = re.compile(r"\bimport\s*\.\s*meta\b(?!\s*\.\s*env\b)")             # .glob and new URL(..., .url) read files at build time
_REMOTE = ("http:", "https:")


def _inside(info: VersionInfo, f: Path, ref: str) -> bool:
    """A local reference must be written plainly and stay inside this version's src/."""
    if "\\" in ref or "?" in ref or "%" in ref:
        return False
    at = os.path.normpath(info.path / ref[1:] if ref.startswith("/") else f.parent / ref)
    src = os.path.normpath(info.path / "src")
    return at == src or at.startswith(src + os.sep)


def _css_refs(info: VersionInfo, f: Path, text: str) -> list[str]:
    bad = []
    for t in (text, _CSS_COMMENT.sub(" ", text)):
        if re.search(r"@[\w-]*\\", t):
            bad.append("@…\\")
        for sp in _CSS_IMPORT.findall(t):
            if not (sp.lower().startswith(_REMOTE) or sp.lower().endswith(".css") and _inside(info, f, sp)):
                bad.append(sp)
        refs = [m[1] for m in _CSS_URL.findall(t)] + [q for part in _IMAGE_SET.findall(t) for _, q in re.findall(r"(['\"])(.*?)\1", part)]
        bad += [u for u in refs if u and not u.lower().startswith((*_REMOTE, "data:", "#", "image/")) and not _inside(info, f, u)]
    return bad


def check_sources(info: VersionInfo) -> None:
    """Allow-list for everything the build reads: which files may exist, and what they may point to."""
    root, bad = info.path, []
    for n in (*_BUILD_CONFIG, "package.json"):
        if not (root / n).is_file() or (root / n).is_symlink() or (root / n).read_text(encoding="utf-8") != (TEMPLATE / n).read_text(encoding="utf-8"):
            bad.append(f"{n} differs from the template")
    page = root / "index.html"
    if not page.is_file() or page.is_symlink() or page.read_text(encoding="utf-8") != index_html(page.read_text(encoding="utf-8")):
        bad.append("index.html differs from the template")
    known = {p.name for p in TEMPLATE.iterdir()}
    bad += [p.name for p in root.iterdir() if p.name not in known and (p.name.startswith(".") or "config" in p.name.lower() or p.suffix.lower() in {".js", ".cjs", ".mjs", ".ts", ".cts", ".mts"})]
    if (root / "src").is_symlink():
        bad.append("src")
    for f in (root / "src").rglob("*"):
        rel = f.relative_to(root).as_posix()
        if f.is_symlink() or not f.is_dir() and not src_ok(rel):
            bad.append(rel)
            continue
        if f.is_dir() or f.suffix.lower() == ".json":
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        if f.suffix.lower() == ".css":
            refs = _css_refs(info, f, text)
        else:
            refs = [m[2] for m in _IMPORT_RE.finditer(text) if (m[2].startswith((".", "/")) and not _inside(info, f, m[2])) or "?" in m[2] or "\\" in m[2] or not m[2].startswith(".") and ".." in m[2]]
            refs += ["import.meta"] if _META.search(text) else []
            refs += [x for v in _TW_VALUE.findall(text) for x in _css_refs(info, f, v + ")")]
        bad += [f"{rel} -> {x[:80]}" for x in refs]
    if bad:
        raise DependencyViolation("files or references outside the allowed source: " + ", ".join(sorted(set(bad))[:10]))


def _pkg_name(spec: str) -> str:
    parts = spec.split("/")
    return "/".join(parts[:2]) if spec.startswith("@") else parts[0]


def check_dependencies(info: VersionInfo) -> None:
    """Hard rule: no new npm deps. (1) workspace package.json must equal the template's,
    (2) every bare import in the workspace source must resolve to a template dependency."""
    tpl = json.loads((TEMPLATE / "package.json").read_text(encoding="utf-8"))
    ws_file = info.path / "package.json"
    ws = json.loads(ws_file.read_text(encoding="utf-8")) if ws_file.exists() else None
    if ws != tpl:
        raise DependencyViolation("package.json differs from the template; adding npm dependencies is not allowed")
    allowed = set(tpl.get("dependencies", {})) | set(tpl.get("devDependencies", {}))
    bad: dict[str, str] = {}
    for f in info.path.rglob("*"):
        if not f.is_file() or f.suffix not in _SRC_EXT or f.relative_to(info.path).parts[0] in {"node_modules", "dist"}:
            continue
        if f.suffix == ".css":
            specs = re.findall(r"@import\s+(?:url\()?['\"]([^'\")]+)", f.read_text(encoding="utf-8", errors="ignore"))
        else:
            specs = [m.group(2) for m in _IMPORT_RE.finditer(f.read_text(encoding="utf-8", errors="ignore"))]
        for sp in specs:
            if sp.startswith((".", "/", "http:", "https:", "data:", "node:", "virtual:")) or sp.endswith((".css", ".json", ".svg", ".png")) and sp.startswith("."):
                continue
            if _pkg_name(sp) not in allowed:
                bad.setdefault(_pkg_name(sp), str(f.relative_to(info.path)))
    loads = css_that_loads_code(info)
    if loads:
        raise DependencyViolation("CSS may not use @config or @plugin: " + ", ".join(loads))
    check_sources(info)
    if bad:
        raise DependencyViolation("imports of packages not in the template: " + ", ".join(f"{k} (in {v})" for k, v in bad.items()))


@dataclass
class BuildResult:
    ok: bool
    log: str
    seconds: float
    fatal: bool = False      # True = policy violation, must not be 'fixed' by retrying


def build_workspace(info: VersionInfo, timeout: int = 180) -> BuildResult:
    try:
        check_dependencies(info)
    except DependencyViolation as e:
        return BuildResult(False, f"DEPENDENCY CHECK FAILED: {e}", 0.0, fatal=True)
    nm = ensure_deps()
    link = info.path / "node_modules"
    if link.is_symlink() or link.exists():
        link.unlink() if link.is_symlink() else shutil.rmtree(link)
    link.symlink_to(nm, target_is_directory=True)
    code, out, secs = _run([str(nm / ".bin" / "vite"), "build"], info.path, timeout)
    link.unlink()                      # keep version dir source-only + dist
    ok = code == 0 and (info.dist / "index.html").exists()
    return BuildResult(ok, out, secs)
