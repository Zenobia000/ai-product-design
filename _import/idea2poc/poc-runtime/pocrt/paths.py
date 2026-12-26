from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent          # poc-runtime/
TEMPLATE = ROOT / "template"
DEPS_DIR = ROOT / ".deps"                              # shared node_modules (installed once)
VERSIONS_DIR = Path(os.environ.get("POC_VERSIONS_DIR", ROOT / "versions"))
PREVIEW_HOST = "127.0.0.1"                              # how this machine reaches the server
PREVIEW_PORT = int(os.environ.get("POC_PREVIEW_PORT", "4173"))


def preview_binds() -> list[str]:
    """Addresses the server listens on: POC_PREVIEW_BIND, several separated by commas. 0.0.0.0 already covers the others.
    Read at the time of use, so a value from .env counts too."""
    hosts = list(dict.fromkeys(h.strip() for h in os.environ.get("POC_PREVIEW_BIND", "").split(",") if h.strip())) or [PREVIEW_HOST]
    return ["0.0.0.0"] if "0.0.0.0" in hosts else hosts


def preview_origin(project_id: str, version: str, port: int | None = None) -> str:
    """Every version has its own host name, so the browser keeps one prototype away from another and from the product."""
    return f"http://{project_id}-{version}.localhost:{port or os.environ.get('POC_PREVIEW_PORT') or 4173}"
