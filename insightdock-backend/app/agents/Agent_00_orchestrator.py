"""相容入口：#0 調度 Agent 已拆成套件 agent_00_orchestrator/。

舊寫法
    from app.agents import Agent_0_orchestrator
仍可匯入；這個檔案讓那些寫法不用改。匯入後拿到的就是 agent_00_orchestrator 套件本身
（同一個物件），所以 monkeypatch.setattr(Agent_0_orchestrator, "research_workflow", ...) 等寫法照常生效。

新程式請直接用：
    from app.agents import agent_00_orchestrator
"""
import sys

from . import agent_00_orchestrator as _package
from .agent_00_orchestrator import *  # noqa: F401,F403 - 讓 IDE／型別檢查器看得到套件的公開名稱

if __name__ == "__main__":
    from .agent_00_orchestrator.__main__ import main

    main()
else:
    sys.modules[__name__] = _package
