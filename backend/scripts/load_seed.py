"""手動載入 demo 種子（冪等）：python scripts/load_seed.py

api 啟動時本來就會載一次；這支給「只想重載種子」或排查用。需要 DATABASE_URL 才會寫進資料庫，
沒設定時只會在記憶體裡跑一遍（用來檢查種子本身能不能載）。
"""

from __future__ import annotations

from insightdock import settings
from insightdock.main import build_services, seed_demo


def main() -> int:
    core = build_services()
    seed_demo(core)
    where = "PostgreSQL" if settings.database_url() else "記憶體（沒有 DATABASE_URL，載完即丟）"
    print(f"種子已載入：{where}")
    for acct in settings.load_demo_accounts():
        for p in core.projects.list_projects(acct["user_id"]):
            print(f"  {acct['user_id']:<6} {p.name}  id={p.id}  path={p.path.value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
