from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent          # poc-runtime/
TEMPLATE = ROOT / "template"
DEPS_DIR = ROOT / ".deps"                              # shared node_modules (installed once)
VERSIONS_DIR = Path(os.environ.get("POC_VERSIONS_DIR", ROOT / "versions"))
PREVIEW_HOST = "127.0.0.1"                              # how this machine reaches the server
PREVIEW_BIND = os.environ.get("POC_PREVIEW_BIND") or PREVIEW_HOST        # where it listens; a container needs 0.0.0.0
PREVIEW_PORT = int(os.environ.get("POC_PREVIEW_PORT", "4173"))


def preview_origin(project_id: str, version: str, port: int | None = None) -> str:
    """Every version has its own host name, so the browser keeps one prototype away from another and from the product."""
    return f"http://{project_id}-{version}.localhost:{port or os.environ.get('POC_PREVIEW_PORT') or 4173}"
