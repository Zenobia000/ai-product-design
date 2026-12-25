"""Each build gets its own directory: versions/<project_id>/v<N>/{src files..., dist/}."""
from __future__ import annotations
import json, os, re, shutil
from dataclasses import dataclass
from pathlib import Path
from .paths import TEMPLATE, VERSIONS_DIR

_SAFE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_SKIP = {"node_modules", "dist", "package-lock.json", "export"}
# What a later version may take over from an earlier one. Everything else (vite, tailwind, postcss, package.json, .env, ...) always comes from the
# template: those files run on this machine during the build, and an earlier version may hold files somebody else wrote.
# LOOKUP: web lookup results shown as a file of the POC (codegen.generate_full). public/assets: pre-recorded speech, copied to dist as is.
LOOKUP = "public/data/lookup_data.json"
_ASSET_EXT = {".wav", ".mp3", ".ogg", ".m4a", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
_SRC_EXT = {".js", ".jsx", ".css", ".json"}
_NAME = re.compile(r"[A-Za-z0-9_](?:[A-Za-z0-9_.-]*[A-Za-z0-9_-])?")           # no leading dot, no colon, backslash or trailing dot
_TITLE = re.compile(r"<title>([^<]*)</title>")
_SPEECH = '    <meta name="tts-manifest" content="assets/tts/manifest.json" />\n'


def src_ok(rel: str) -> bool:
    """The only files allowed under src/ (allow-list): tools used by the build look for their own settings in every folder next to the source."""
    parts = rel.split("/")
    low = [p.lower() for p in parts]
    return (len(parts) > 1 and parts[0] == "src" and all(_NAME.fullmatch(p) for p in parts[1:])
            and not any(p in {"node_modules", "dist", "export"} for p in low)
            and Path(low[-1]).suffix in _SRC_EXT and ".config." not in low[-1]
            and not low[-1].startswith(("package.", "package-lock.", "tsconfig", "jsconfig")))


def asset_ok(rel: str) -> bool:
    """manifest.json: which sentence uses which recording."""
    parts = rel.split("/")
    return (len(parts) > 2 and parts[:2] == ["public", "assets"] and all(_NAME.fullmatch(p) for p in parts)
            and (parts[-1] == "manifest.json" or Path(parts[-1]).suffix.lower() in _ASSET_EXT))


def index_html(old: str = "", speech: bool = False) -> str:
    """The template's page with the title and the speech tag of `old`; nothing else is taken over. speech: add the speech tag."""
    page = (TEMPLATE / "index.html").read_text(encoding="utf-8")
    title = _TITLE.search(old)
    if title:
        page = _TITLE.sub(lambda _: title[0], page, count=1)
    return page.replace("  </head>", _SPEECH + "  </head>", 1) if speech or 'name="tts-manifest"' in old else page


def _ignore(folder: str, names: list[str]) -> set[str]:
    return {n for n in names if n in _SKIP or (Path(folder) / n).is_symlink()}


def safe_id(s: str) -> str:
    if not _SAFE.match(s) or s in {".", ".."}:
        raise ValueError(f"unsafe project id: {s!r}")
    return s


@dataclass
class VersionInfo:
    project_id: str
    version: str          # "v1"
    path: Path            # workspace dir

    @property
    def dist(self) -> Path:
        return self.path / "dist"


class VersionStore:
    def __init__(self, root: Path | None = None):
        self.root = Path(root) if root else VERSIONS_DIR

    def project_dir(self, project_id: str) -> Path:
        return self.root / safe_id(project_id)

    def list_versions(self, project_id: str) -> list[str]:
        d = self.project_dir(project_id)
        if not d.exists():
            return []
        vs = [p.name for p in d.iterdir() if p.is_dir() and re.fullmatch(r"v\d+", p.name)]
        return sorted(vs, key=lambda v: int(v[1:]))

    def get(self, project_id: str, version: str) -> VersionInfo:
        if not re.fullmatch(r"v\d+", version):
            raise ValueError(f"bad version {version!r}")
        return VersionInfo(project_id, version, self.project_dir(project_id) / version)

    def create(self, project_id: str, copy_from: str | None = None) -> VersionInfo:
        """Allocate next version dir seeded from the template (or from an earlier version for fix rounds)."""
        existing = self.list_versions(project_id)
        n = int(existing[-1][1:]) + 1 if existing else 1
        info = self.get(project_id, f"v{n}")
        info.path.mkdir(parents=True, exist_ok=False)
        shutil.copytree(TEMPLATE, info.path, dirs_exist_ok=True, ignore=_ignore)
        if copy_from:
            old = self.get(project_id, copy_from).path
            for top, ok in (("src", src_ok), ("public/assets", asset_ok), ("public/data", LOOKUP.__eq__)):
                if (old / top).resolve() != old.resolve() / top or not (old / top).is_dir():      # a link on the way: not taken over
                    continue
                shutil.rmtree(info.path / top, ignore_errors=True)
                for folder, dirs, names in os.walk(old / top):
                    dirs[:] = [d for d in dirs if not (Path(folder) / d).is_symlink()]
                    for n in names:
                        f = Path(folder) / n
                        rel = f.relative_to(old).as_posix()
                        if ok(rel) and not f.is_symlink():
                            (info.path / rel).parent.mkdir(parents=True, exist_ok=True)
                            shutil.copyfile(f, info.path / rel)
            page = old / "index.html"
            if page.is_file() and not page.is_symlink():
                (info.path / "index.html").write_text(index_html(page.read_text(encoding="utf-8", errors="replace")), encoding="utf-8")
        return info

    def write_meta(self, info: VersionInfo, meta: dict) -> None:
        (info.path / "poc_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    def read_meta(self, info: VersionInfo) -> dict:
        p = info.path / "poc_meta.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def write_file(self, info: VersionInfo, rel: str, content: str) -> None:
        """Write generated code: only what src_ok / asset_ok allow, never the files that configure the build."""
        target = (info.path / rel).resolve()
        if info.path.resolve() not in target.parents:
            raise ValueError(f"path escapes sandbox: {rel}")
        at = target.relative_to(info.path.resolve()).as_posix()
        if not (src_ok(at) or asset_ok(at) or at == LOOKUP):
            raise ValueError(f"not allowed to write: {rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
