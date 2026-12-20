"""提示詞模板（Jinja2）。提示詞不含任何傳輸路徑或 Adapter 資訊。"""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

_ENV = Environment(
    loader=FileSystemLoader(str(Path(__file__).parent)),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
    autoescape=False,
)


def render(name: str, **context: object) -> str:
    return _ENV.get_template(f"{name}.md").render(**context).strip()


def system_prompt() -> str:
    return render("system")
