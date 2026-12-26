"""The PAID comparisons of cluster_compare.py, pain_compare.py and debate_compare.py, run by the user in their own terminal (Windows, macOS or Linux; needs only Python and Docker):

  python run_paid.py <dump.json> <marks.json> --key-file <path of the .env>
  python run_paid.py --pains --key-file <path of the .env>                    old and new way of finding pain points, on fixed posts
  python run_paid.py --debate --key-file <path of the .env>                   old and new debate prompt, on fixed topics
  python run_paid.py <dump.json> <marks.json> --fake          rehearsal: made-up replies, the key file is not opened

Takes ONE value from the key file, ANTHROPIC_API_KEY, and hands it to the container by name only: not printed, not written, not on a command line.
At most US$0.10 a run (cluster_compare: four requests; the others print their number first); no backup model, no retry. The cost is printed: add it to the total of the trial by hand."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

KEY = "ANTHROPIC_API_KEY"
SOURCE = Path(__file__).resolve().parents[4]                    # idea2poc
CONFIG = {"LLM_PROVIDER": "anthropic", "LLM_BUDGET_USD": "0.10", "LLM_MAX_RETRIES": "0", "LLM_FALLBACK_DEFAULT": "none", "LLM_USAGE_LOG": "/tmp/usage.jsonl",
          "LLM_QUOTA_DB": "/tmp/quota.db", "LITELLM_LOCAL_MODEL_COST_MAP": "True", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "/src", "PYTHONIOENCODING": "utf-8"}


def key_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = line.strip().removeprefix("export ").partition("=")
        if sep and name.strip() == KEY:
            return value.strip().strip("\"'")
    return ""


def command(dump: Path | None, marks: Path | None, image: str, fake: bool, what: str = "", repeat: int = 2) -> list[str]:
    config = {**CONFIG, **({"LLM_MOCK": "1"} if fake else {})}
    return ["docker", "run", "--rm", "--cpus=1", "--memory=1g", *(["--network", "none"] if fake else []), *[x for k, v in config.items() for x in ("-e", f"{k}={v}")],
            *([] if fake else ["-e", KEY]), "-v", f"{SOURCE}:/src:ro",
            *(["-v", f"{dump.resolve()}:/in/dump.json:ro", "-v", f"{marks.resolve()}:/in/marks.json:ro"] if dump and marks else []), "-w", "/tmp", image, "/venv/bin/python", "-m",
            *(["backend.agents.research.eval.cluster_compare", "/in/dump.json", "--pay", "--off-topic", "/in/marks.json"] if dump and marks
              else [f"backend.agents.research.eval.{what}", "--pay", "--repeat", str(repeat)])]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dump", type=Path, nargs="?")
    p.add_argument("marks", type=Path, nargs="?")
    p.add_argument("--pains", action="store_true", help="compare the old and the new way of finding pain points")
    p.add_argument("--debate", action="store_true", help="compare the old and the new debate prompt")
    p.add_argument("--repeat", type=int, choices=range(1, 6), help="with --pains (3) or --debate (2): times per case and way")
    p.add_argument("--key-file", type=Path)
    p.add_argument("--fake", action="store_true")
    p.add_argument("--image", default="ai-llm-tools-test:latest")
    a = p.parse_args(argv)
    if a.pains + a.debate + bool(a.dump or a.marks) != 1 or bool(a.dump) != bool(a.marks):
        p.error("give <dump.json> <marks.json>, or --pains, or --debate")
    env = {k: v for k, v in os.environ.items() if k != KEY}
    if not a.fake:
        if (SOURCE / ".env").exists() or (SOURCE / "backend" / ".env").exists():
            sys.exit("專案資料夾裡有 .env，容器會讀到裡面的其他設定。沒有執行。")
        value = key_of(a.key_file) if a.key_file else ""
        if not value:
            sys.exit("金鑰：沒有。沒有執行。")
        env[KEY] = value
    print("金鑰：" + ("不需要（預演，假回覆）" if a.fake else "有"), flush=True)
    return subprocess.run(command(a.dump, a.marks, a.image, a.fake, "debate_compare" if a.debate else "pain_compare", a.repeat or (2 if a.debate else 3)), env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
