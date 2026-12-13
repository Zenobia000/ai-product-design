"""④ 說話者分離：pyannote.audio。

假模型：用範例檔裡的說話者。
真模型：需要 Hugging Face token，並先到模型頁面同意使用條款。
"""
import json
from functools import lru_cache

from ..config import settings


@lru_cache(maxsize=1)
def _load_pipeline():
    from pyannote.audio import Pipeline
    return Pipeline.from_pretrained("pyannote/speaker-diarization-3.1",
                                    use_auth_token=settings.HF_TOKEN)


def diarize(audio_path: str) -> list[dict]:
    """回傳 [{"start": 秒, "end": 秒, "speaker": "SPEAKER_00"}]"""
    if settings.USE_FAKE_DIARIZE:
        data = json.loads((settings.SAMPLE_DIR / "sample_transcript.json").read_text(encoding="utf-8"))
        return [{"start": s["start"], "end": s["end"], "speaker": s["speaker"]} for s in data["segments"]]

    result = _load_pipeline()(audio_path)
    return [{"start": turn.start, "end": turn.end, "speaker": spk}
            for turn, _, spk in result.itertracks(yield_label=True)]


def assign_speakers(segments: list[dict], turns: list[dict]) -> list[dict]:
    """把轉錄段落對到說話者：取時間重疊最多的那位。"""
    out = []
    for seg in segments:
        best, best_overlap = "未知", 0.0
        for t in turns:
            overlap = min(seg["end"], t["end"]) - max(seg["start"], t["start"])
            if overlap > best_overlap:
                best, best_overlap = t["speaker"], overlap
        out.append({**seg, "speaker": best})
    return out
