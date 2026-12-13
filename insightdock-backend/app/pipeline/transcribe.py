"""④ 精準轉錄：Whisper（faster-whisper）。

假模型：讀 sample_data/sample_transcript.json，不用裝模型也能跑完整條流程。
真模型：USE_FAKE_TRANSCRIBE=false，第一次呼叫時才載入，之後重複使用（不要每次都重新載入）。
"""
import json
from functools import lru_cache

from ..config import settings


@lru_cache(maxsize=1)
def _load_whisper():
    from faster_whisper import WhisperModel
    device = settings.WHISPER_DEVICE
    compute_type = "int8" if device in ("cpu", "auto") else "float16"
    return WhisperModel(settings.WHISPER_MODEL, device=device, compute_type=compute_type)


def transcribe(audio_path: str) -> list[dict]:
    """回傳 [{"start": 秒, "end": 秒, "text": "..."}]"""
    if settings.USE_FAKE_TRANSCRIBE:
        data = json.loads((settings.SAMPLE_DIR / "sample_transcript.json").read_text(encoding="utf-8"))
        return [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in data["segments"]]

    model = _load_whisper()
    # initial_prompt 放專案詞庫，幫 Whisper 認得專有名詞、中英夾雜的詞
    prompt = "以下是繁體中文的使用者訪談。" + "、".join(settings.PROJECT_VOCAB)
    segments, _info = model.transcribe(audio_path, language="zh", initial_prompt=prompt,
                                       vad_filter=True)
    return [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segments]
