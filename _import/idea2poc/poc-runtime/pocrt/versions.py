"""Each build gets its own directory: versions/<project_id>/v<N>/{src files..., dist/}."""
from __future__ import annotations
import json, re, shutil
from dataclasses import dataclass
from pathlib import Path
from .paths import TEMPLATE, VERSIONS_DIR

_SAFE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_SKIP = {"node_modules", "dist", "package-lock.json", "export"}
# What a later version may take over from an earlier one. Everything else (vite, tailwind, postcss, package.json, .env, ...) always comes from the
# template: those files run on this machine during the build, and an earlier version may hold files somebody else wrote.
# public/assets holds the pre-recorded speech; it is copied to dist as is and never executed by the build.
_CARRY = ("src", "public/assets")
_ASSET_EXT = {".wav", ".mp3", ".ogg", ".m4a", ".png", ".jpg", ".jpeg", ".gif", ".webp"}


def _asset_ok(name: str) -> bool:
    return name == "manifest.json" or Path(name).suffix.lower() in _ASSET_EXT       # manifest.json: which sentence uses which recording


def _ignore(folder: str, names: list[str]) -> set[str]:
    return {n for n in names if n in _SKIP or (Path(folder) / n).is_symlink()}


def _ignore_assets(folder: str, names: list[str]) -> set[str]:
    return _ignore(folder, names) | {n for n in names if not (Path(folder) / n).is_dir() and not _asset_ok(n)}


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
            for rel in _CARRY:
                if (old / rel).is_dir() and not any(p.is_symlink() for p in (old / rel, (old / rel).parent)):
                    shutil.rmtree(info.path / rel, ignore_errors=True)
                    shutil.copytree(old / rel, info.path / rel, ignore=_ignore if rel == "src" else _ignore_assets)
            page = old / "index.html"
            if page.is_file() and not page.is_symlink():
                shutil.copyfile(page, info.path / "index.html")
        return info

    def write_meta(self, info: VersionInfo, meta: dict) -> None:
        (info.path / "poc_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    def read_meta(self, info: VersionInfo) -> dict:
        p = info.path / "poc_meta.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def write_file(self, info: VersionInfo, rel: str, content: str) -> None:
        """Write generated code: only src/, public/assets/ and index.html, never the files that configure the build."""
        target = (info.path / rel).resolve()
        if info.path.resolve() not in target.parents:
            raise ValueError(f"path escapes sandbox: {rel}")
        at = target.relative_to(info.path.resolve()).as_posix()
        if not (at == "index.html" or at.startswith("src/") or at.startswith("public/assets/") and _asset_ok(target.name)):
            raise ValueError(f"not allowed to write: {rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
