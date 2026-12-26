"""Does 「地圖」 mean a real place? 「地圖、地點、距離、定位」 are also said of game levels, mind maps, site maps and markets, so they never
decide by themselves: something in the product has to point at the real world (附近, 導航, 店家, 停車, 教室…). Keyword rules, no model call."""
from __future__ import annotations

import re
from typing import Iterable

SIM = "以模擬方式呈現"                      # lines #0 writes itself (pm/simulated.py): never a clue about what the user wants
SIM_MAP = "以模擬方式呈現：定位／地圖"
# enough by itself
NEAR = (r"附近|周邊(?!商品|產品|設備|配件)|鄰近|離(?:我|你|家|使用者|公司|學校)|導航|GPS|店家|景點|停車|充電站|加油站|"
        r"找.{0,4}(?:店|餐廳|診所|藥局|廁所)")
# says nothing without a clue
VAGUE = r"(?<!網站)(?<!心智)(?<!知識)地圖|(?<!產品)(?<!市場)(?<!品牌)定位|地點|路線|距離|據點|站點|攤位|哪裡有|在哪"
_WORLD = re.compile(NEAR + r"|地址|街道|縣市|行政區|公里|步行|開車|騎車|單車|公車|捷運|車站|通勤|接送|外送|配送|物流|叫車|旅遊|旅行|觀光|登山|健行|散步|跑步|"
                    r"餐廳|咖啡廳|診所|醫院|藥局|廁所|門市|公園|校園|校區|教室|大樓|里民|鄰居|社區|Google\s*(?:地圖|Maps)", re.I)
_VAGUE, _NEAR = re.compile(VAGUE, re.I), re.compile(NEAR, re.I)
_POSITION = re.compile(r"(?<!網站)(?<!心智)(?<!知識)地圖|(?<!產品)(?<!市場)(?<!品牌)定位|GPS|附近的|離我|距離|導航", re.I)


def own_words(texts: Iterable) -> list[str]:
    """Without the lines the system wrote about how the POC simulates things."""
    return [str(t) for t in texts or [] if t and SIM not in str(t)]


def real(texts: Iterable) -> bool:
    return any(_WORLD.search(t) for t in own_words(texts))


def clue(text: str, world: bool) -> bool:
    """This text asks for a real map; world: something else in the product points at the real world."""
    return bool(_NEAR.search(text) or (world and _VAGUE.search(text)))


def positioned(*texts: str) -> bool:
    """Position or a map is mentioned, and it is a real one."""
    said = own_words(texts)
    return real(said) and any(_POSITION.search(t) for t in said)


def constraints(brief: dict | None, *more: str) -> list:
    """The brief's constraints without 「定位／地圖：…」 when nothing in it is about a real place (briefs written before 2026-12-26)."""
    b = brief if isinstance(brief, dict) else {}
    rows = b.get("constraints") if isinstance(b.get("constraints"), list) else []
    texts = [str(b.get("title") or ""), str(b.get("one_liner") or ""), *more]
    for k in ("target_users", "must_have", "nice_to_have", "pain_points"):
        texts += [str(x) for x in (b[k] if isinstance(b.get(k), list) else [])]
    texts += [str(a.get("description") or "") for a in (b.get("acceptance_criteria") if isinstance(b.get("acceptance_criteria"), list) else []) if isinstance(a, dict)]
    return list(rows) if real([*texts, *(str(x) for x in rows)]) else [x for x in rows if SIM_MAP not in str(x)]
