"""命令列入口：python main.py <指令>。"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from design_master.bootstrap import AdapterConfigError, assemble
from design_master.config import Settings, load_settings
from design_master.core.errors import DesignMasterError
from design_master.core.llm import StructuredLLM
from design_master.core.workflow import RunReport


class SecretFilter(logging.Filter):
    def __init__(self, secrets: list[str]) -> None:
        super().__init__()
        self.secrets = [s for s in secrets if s]

    def filter(self, record: logging.LogRecord) -> bool:
        if self.secrets:
            msg = record.getMessage()
            for s in self.secrets:
                msg = msg.replace(s, "***")
            record.msg, record.args = msg, ()
        return True


def setup_logging(settings: Settings, verbose: bool) -> None:
    log_dir = settings.storage_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(logging.INFO)
    flt = SecretFilter([settings.llm_api_key, settings.llm_cloud_api_key])
    fh = logging.FileHandler(log_dir / "design_master.log", encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s：%(message)s"))
    fh.addFilter(flt)
    root.addHandler(fh)
    sh = logging.StreamHandler(sys.stderr)
    sh.setLevel(logging.INFO if verbose else logging.WARNING)
    sh.setFormatter(logging.Formatter("  · %(message)s"))
    sh.addFilter(flt)
    root.addHandler(sh)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def _print(report: RunReport) -> None:
    for m in report.messages:
        print(f"- {m}")
    print(f"\n任務 {report.task_id or '—'}｜狀態：{report.state}")


def _resolve_task(asm, task: str | None) -> str:
    if task:
        return task
    tasks = asm.repo.list_tasks()
    if len(tasks) == 1:
        return tasks[0]
    raise SystemExit(f"請用 --task 指定任務（現有：{tasks or '無'}）")


def cmd_status(asm, args) -> None:
    tasks = [args.task] if args.task else asm.repo.list_tasks()
    print(f"研究輸入：{asm.research_input.name}（{asm.research_input.mode}）")
    print(f"管理審核：{asm.review.name}（{asm.review.mode}）")
    print(f"設計輸出：{asm.output.name}（{asm.output.mode}）")
    print(f"LLM（地端）：{getattr(asm.llm, 'model', '未配置')}（{asm.settings.llm_provider}）")
    cloud = asm.workflow.cloud_provider
    print(f"LLM（雲端，只用於 exportable 資料）：{getattr(cloud, 'model', '') + '（' + asm.settings.llm_cloud_provider + '）' if cloud else '未啟用'}")
    print(f"互動原型產生方式：{asm.settings.prototype_generator}\n")
    if not tasks:
        print("尚無任務")
        return
    for tid in tasks:
        t = asm.repo.load_task(tid)
        if t is None:
            print(f"找不到任務 {tid}")
            continue
        print(f"任務 {t.task_id}（專案 {t.project_id}）｜狀態 {t.state.value}")
        print(f"  研究版本 {t.current_research_version or '—'}｜共同規格 v{t.current_spec_version or '—'}｜方案組 v{t.current_set_version or '—'}")
        from design_master.core.state import run_view

        run = t.latest_run()
        if run is not None:
            print(f"  Run 狀態（docs 用詞）：{run_view(t)}｜最近 Run {run.run_id}（{run.task_type}，{run.status}，路由 {run.route}，發起者 {run.created_by}"
                  + (f"，錯誤碼 {run.error_code}" if run.error_code else "") + "）")
        health = asm.workflow.run_health(t)
        if health:
            print(f"  {health}")
        if t.route_override:
            print(f"  路由覆寫：{t.route_override}（只走地端）")
        proto = asm.workflow.current_prototype(t)
        if proto is not None:
            print(f"  互動原型：{proto.prototype_id} v{proto.version}（{'已登錄：' + proto.confirmed_by if proto.confirmed_at else '待設計師確認'}）"
                  f"｜{proto.bundle_path}")
        if t.last_error:
            print(f"  最近錯誤：{t.last_error[:300]}")
        for h in t.history[-6:]:
            print(f"  {h.at}  {h.from_state.value} → {h.to_state.value}：{h.reason}")


def cmd_reviews(asm, args) -> None:
    pending = getattr(asm.review, "pending", None)
    if pending is None:
        print(f"審核模式為 {asm.review.mode}，不由這裡輸入")
        return
    items = pending()
    if not items:
        print("沒有待審核的請求")
    for r in items:
        print(f"{r.request_id}｜第{'一' if r.gate == 1 else '二'}道｜任務 {r.task_id}｜研究 {r.research_version}｜規格 v{r.spec_version}"
              + (f"｜方案組 v{r.set_version}" if r.set_version else ""))
        print(f"  審閱資料：{asm.settings.storage_dir / 'review_proxy' / 'requests' / (r.request_id + '.md')}")
        for loc in r.document_locations:
            print(f"  文件：{loc}")


def cmd_review(asm, args) -> None:
    record = getattr(asm.review, "record_decision", None)
    if record is None:
        raise SystemExit(f"目前審核模式是 {asm.review.mode}，不能人工輸入審核結果")
    res = record(args.request, args.decision, score=args.score, critical_issues=args.critical,
                 revision_instructions=args.revise, supplement_requests=args.supplement,
                 comments=args.comment or "", reviewer=args.by)
    print(f"已記錄人工暫代審核：{res.request_id} → {res.decision}（分數 {res.score}）")
    print("接著執行 python main.py run 讓設計大師讀取結果")


def cmd_check_llm(asm, args) -> None:
    from pydantic import BaseModel

    class Ping(BaseModel):
        ok: bool
        message: str

    if asm.llm is None:
        raise SystemExit("LLM 未配置")
    llm = StructuredLLM(asm.llm, retry_limit=2)
    out = llm.generate("你是連線測試。", "回覆 ok=true，message 用繁體中文寫「連線成功」。", Ping, "check-llm")
    print(f"模型 {asm.llm.model} 回覆：{out.model_dump()}（{llm.tokens_used} tokens）")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="design-master", description="設計大師（Design Master Agent）")
    p.add_argument("-v", "--verbose", action="store_true", help="顯示進度")
    p.add_argument("--env", type=Path, help="指定 .env 檔")
    sub = p.add_subparsers(dest="cmd", required=True)

    def task_arg(sp, required=False):
        sp.add_argument("--task", required=required)

    sp = sub.add_parser("status", help="顯示 Adapter 與任務狀態"); task_arg(sp)
    sp = sub.add_parser("run", help="推進任務（接收研究、送審、生成、發布）"); task_arg(sp)
    sub.add_parser("reviews", help="列出待人工暫代審核的請求")
    sp = sub.add_parser("review", help="輸入人工暫代管理大師審核結果")
    sp.add_argument("--request", required=True)
    sp.add_argument("--decision", required=True, choices=["approve", "reject"])
    sp.add_argument("--score", type=float)
    sp.add_argument("--critical", action="append", default=[], help="重大缺失（可多次）")
    sp.add_argument("--revise", action="append", default=[], help="修正指示（可多次）")
    sp.add_argument("--supplement", action="append", default=[], help="要求研究大師補充的資料（可多次）")
    sp.add_argument("--comment")
    sp.add_argument("--by")
    confirm_help = "二次確認：先不加此參數執行一次，看確認摘要與確認碼，再加 --confirm <確認碼>"
    sp = sub.add_parser("select", help="選擇已通過兩道審核的方案（二次確認），並產生互動原型"); task_arg(sp)
    sp.add_argument("--proposal", required=True); sp.add_argument("--confirm", nargs="?", const="", default=None, help=confirm_help)
    sp.add_argument("--note", default=""); sp.add_argument("--by")
    sp = sub.add_parser("prototype-revise", help="要求修改互動原型（可循環，每次寫新版本）"); task_arg(sp)
    sp.add_argument("--instruction", action="append", default=[]); sp.add_argument("--html", help="設計師手動修改後的 HTML 檔")
    sp.add_argument("--by")
    sp = sub.add_parser("prototype-confirm", help="確認登錄互動原型（二次確認）"); task_arg(sp)
    sp.add_argument("--confirm", nargs="?", const="", default=None, help=confirm_help); sp.add_argument("--by")
    sp = sub.add_parser("prototype-retry", help="原型產生失敗後重試"); task_arg(sp)
    sp.add_argument("--onprem", action="store_true", help="雲端模型不可用時，改用地端重試（不會自動改走）"); sp.add_argument("--by")
    sp = sub.add_parser("back-to-selection", help="換提案：回到三方案選擇"); task_arg(sp); sp.add_argument("--by")
    sp = sub.add_parser("handoff", help="把已登錄的原型與核定設計送交開發大師（二次確認）"); task_arg(sp)
    sp.add_argument("--confirm", nargs="?", const="", default=None, help=confirm_help); sp.add_argument("--by")
    sp = sub.add_parser("revise", help="要求修改某方案（需重新審核）"); task_arg(sp)
    sp.add_argument("--proposal", required=True); sp.add_argument("--instruction", action="append", required=True)
    sp.add_argument("--by")
    sp = sub.add_parser("mix", help="混合方案（需重新審核）"); task_arg(sp)
    sp.add_argument("--base", required=True); sp.add_argument("--with", dest="others", action="append", required=True)
    sp.add_argument("--instruction", action="append", default=[]); sp.add_argument("--by")
    sp = sub.add_parser("redo", help="重新設計三方案（需重新審核）"); task_arg(sp)
    sp.add_argument("--instruction", action="append", default=[]); sp.add_argument("--by")
    sp = sub.add_parser("reject-all", help="拒絕全部方案"); task_arg(sp)
    sp.add_argument("--reason", required=True); sp.add_argument("--by")
    sp = sub.add_parser("request-research", help="要求研究大師補資料"); task_arg(sp)
    sp.add_argument("--item", action="append", required=True); sp.add_argument("--by")
    sp = sub.add_parser("retry-generation", help="生成失敗後重試"); task_arg(sp)
    sp.add_argument("--fresh-strategies", action="store_true",
                    help="重新制定三個設計方向並重建三個方案（預設沿用快取，只重跑失敗的部分）")
    sp.add_argument("--onprem", action="store_true", help="雲端模型不可用時，改用地端重試（不會自動改走）")
    sp.add_argument("--by")
    sp = sub.add_parser("resume", help="恢復暫停的任務"); task_arg(sp)
    sp = sub.add_parser("cancel", help="取消任務"); task_arg(sp); sp.add_argument("--reason", required=True)
    sp = sub.add_parser("handoff-status", help="查詢交接狀態"); task_arg(sp)
    sub.add_parser("check-llm", help="測試 LLM 連線")
    sub.add_parser("config", help="顯示生效設定（Key 已遮蔽）")
    return p


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    settings = load_settings(args.env)
    setup_logging(settings, args.verbose)
    progress = (lambda m: print(f"  … {m}", file=sys.stderr, flush=True)) if args.verbose else None
    try:
        if args.cmd == "config":
            print(json.dumps(settings.redacted(), ensure_ascii=False, indent=2))
            return 0
        asm = assemble(settings, progress=progress)
        wf = asm.workflow
        who = getattr(args, "by", None) or settings.user_name
        if args.cmd == "status":
            cmd_status(asm, args)
        elif args.cmd == "run":
            _print(wf.run(args.task))
        elif args.cmd == "reviews":
            cmd_reviews(asm, args)
        elif args.cmd == "review":
            cmd_review(asm, args)
        elif args.cmd == "select":
            _print(wf.select(_resolve_task(asm, args.task), args.proposal, args.confirm is not None, who, args.note,
                             args.confirm or None))
        elif args.cmd == "prototype-revise":
            if not args.instruction and not args.html:
                raise SystemExit("請給 --instruction 或 --html")
            _print(wf.prototype_revise(_resolve_task(asm, args.task), args.instruction, who, args.html))
        elif args.cmd == "prototype-confirm":
            _print(wf.prototype_confirm(_resolve_task(asm, args.task), args.confirm is not None, who, args.confirm or None))
        elif args.cmd == "prototype-retry":
            _print(wf.prototype_retry(_resolve_task(asm, args.task), who, args.onprem))
        elif args.cmd == "back-to-selection":
            _print(wf.back_to_selection(_resolve_task(asm, args.task), who))
        elif args.cmd == "handoff":
            _print(wf.handoff(_resolve_task(asm, args.task), args.confirm is not None, who, args.confirm or None))
        elif args.cmd == "revise":
            _print(wf.revise(_resolve_task(asm, args.task), args.proposal, args.instruction, who))
        elif args.cmd == "mix":
            _print(wf.mix(_resolve_task(asm, args.task), args.base, args.others, args.instruction, who))
        elif args.cmd == "redo":
            _print(wf.redo(_resolve_task(asm, args.task), args.instruction, who))
        elif args.cmd == "reject-all":
            _print(wf.reject_all(_resolve_task(asm, args.task), args.reason, who))
        elif args.cmd == "request-research":
            _print(wf.request_research(_resolve_task(asm, args.task), args.item, who))
        elif args.cmd == "retry-generation":
            _print(wf.retry_generation(_resolve_task(asm, args.task), args.fresh_strategies, args.onprem, who))
        elif args.cmd == "resume":
            _print(wf.resume(_resolve_task(asm, args.task)))
        elif args.cmd == "cancel":
            _print(wf.cancel(_resolve_task(asm, args.task), args.reason))
        elif args.cmd == "handoff-status":
            _print(wf.check_handoff(_resolve_task(asm, args.task)))
        elif args.cmd == "check-llm":
            cmd_check_llm(asm, args)
    except (DesignMasterError, AdapterConfigError, ValueError, KeyError, FileNotFoundError) as exc:
        logging.getLogger(__name__).error("%s", exc)
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
