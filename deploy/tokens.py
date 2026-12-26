"""產生後端與執行器互相呼叫用的兩個 token。已經有就沿用：只重開其中一邊時，兩邊才不會不同。"""
import os
import secrets
from pathlib import Path

for name in ("internal", "backend"):
    p = Path("/var/lib/app/tokens") / name
    if not p.is_file() or len(p.read_text()) < 32:
        t = p.with_suffix(".tmp")
        t.write_text(secrets.token_hex(32))
        t.chmod(0o444)                 # 執行器用另一個使用者讀；這個 volume 只掛給後端與執行器
        os.replace(t, p)
