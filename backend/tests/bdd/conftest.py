"""BDD 共用：每個 scenario 一個 ctx 字典，存放步驟間共享的狀態。

.feature 只存在 docs/03_bdd/features/（pyproject 的 bdd_features_base_dir），不複製。
CORE 沒有自己的 Feature；這裡綁的是各模組 Scenario 中用到共用能力的那幾則，
以替身消費者（tests/support.py）驗同一組 Then 斷言。
"""

from __future__ import annotations

import pytest


@pytest.fixture
def ctx() -> dict:
    return {}
