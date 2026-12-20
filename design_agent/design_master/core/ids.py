"""穩定識別碼：由一般程式（非 LLM）指派方案專屬 ID 並改寫所有參照。

LLM 可使用任意區域代號（FR-1、F1…）；這裡統一改為 `<方案>-<類別>-<三位數>`，
例如 B-FR-003。共同需求 REQ-xxx 為三方案共用，保持不變。
"""

from __future__ import annotations

import re

from design_master.core.models import CoreStage, SystemStage, UXStage


def _key(raw: str) -> str:
    return re.sub(r"[\s_]+", "", raw or "").upper()


class IdMap:
    def __init__(self, pid: str) -> None:
        self.pid = pid
        self.maps: dict[str, dict[str, str]] = {}

    def assign(self, kind: str, items: list, attr: str = "id") -> None:
        mapping = self.maps.setdefault(kind, {})
        seen: set[str] = set()
        for n, it in enumerate(items, 1):
            new = f"{self.pid}-{kind}-{n:03d}"
            old = _key(getattr(it, attr))
            if old and old not in seen:
                mapping[old] = new
                # 也接受只有數字或已正規化的寫法
                m = re.search(r"(\d+)$", old)
                if m:
                    mapping.setdefault(f"{kind}-{int(m.group(1))}", new)
                    mapping.setdefault(f"{kind}{int(m.group(1))}", new)
                seen.add(old)
            mapping[_key(new)] = new
            setattr(it, attr, new)

    def ref(self, kind: str, raw: str) -> str:
        k = _key(raw)
        mapping = self.maps.get(kind, {})
        if k in mapping:
            return mapping[k]
        m = re.search(rf"{kind}-?0*(\d+)$", k)
        if m:
            cand = f"{kind}-{int(m.group(1))}"
            if cand in mapping:
                return mapping[cand]
        return raw  # 懸空參照保留原樣，交由驗證器報錯

    def refs(self, kind: str, raws: list[str]) -> list[str]:
        out: list[str] = []
        for r in raws:
            v = self.ref(kind, r)
            if v not in out:
                out.append(v)
        return out


def normalize_core(core: CoreStage, ids: IdMap) -> None:
    ids.assign("FR", core.features)
    ids.assign("AC", core.acceptance)
    ids.assign("NFR", core.nfrs)
    ids.assign("MOD", core.modules)
    for f in core.features:
        f.req_ids = [r.strip().upper() for r in f.req_ids]
    for ac in core.acceptance:
        ac.feature_id = ids.ref("FR", ac.feature_id)
    for m in core.modules:
        m.feature_ids = ids.refs("FR", m.feature_ids)
    for ph in core.roadmap:
        ph.feature_ids = ids.refs("FR", ph.feature_ids)
    for cc in core.constraint_compliance:
        cc.constraint_id = cc.constraint_id.strip().upper()


def normalize_ux(ux: UXStage, ids: IdMap) -> None:
    ids.assign("UI", ux.screens)
    ids.assign("CMP", ux.components)
    ids.assign("FLOW", ux.flows)
    for s in ux.screens:
        s.feature_ids = ids.refs("FR", s.feature_ids)
        s.component_ids = ids.refs("CMP", s.component_ids)
        for region in s.layout:
            region.component_ids = ids.refs("CMP", region.component_ids)
        # 區塊內引用的元件也併入畫面元件清單
        for region in s.layout:
            for c in region.component_ids:
                if c not in s.component_ids:
                    s.component_ids.append(c)
    for fl in ux.flows:
        fl.feature_ids = ids.refs("FR", fl.feature_ids)
        step_map: dict[str, str] = {}
        for n, st in enumerate(fl.steps, 1):
            new = f"{fl.id}-S{n}"
            step_map[_key(st.id or f"S{n}")] = new
            st.id = new
        for st in fl.steps:
            st.screen_id = ids.ref("UI", st.screen_id) if st.screen_id else ""
            st.next = [step_map.get(_key(n), n) for n in st.next]


def normalize_system(system: SystemStage, ids: IdMap) -> None:
    ids.assign("DATA", system.data_entities)
    ids.assign("RISK", system.risks)
    ids.assign("DEC", system.decisions)
    for d in system.data_entities:
        d.feature_ids = ids.refs("FR", d.feature_ids)
    for dec in system.decisions:
        dec.req_ids = [r.strip().upper() for r in dec.req_ids]
