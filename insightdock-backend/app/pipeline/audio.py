"""影音處理：把講到個資的時間段靜音（FFmpeg）。

MUTE_AUDIO=true 且電腦有安裝 ffmpeg 才會執行。
注意：逐字稿只有段落層級的時間，所以會把「整段」含個資的話靜音；
要做到只靜音個資那幾個字，需要 Whisper 的 word_timestamps=True。
"""
import shutil
import subprocess


def build_mute_command(src: str, dst: str, ranges: list[tuple[float, float]]) -> list[str]:
    if not ranges:
        return ["ffmpeg", "-y", "-i", src, "-c", "copy", dst]
    expr = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in ranges)
    return ["ffmpeg", "-y", "-i", src, "-af", f"volume=enable='{expr}':volume=0", "-c:v", "copy", dst]


def mute_ranges(src: str, dst: str, ranges: list[tuple[float, float]]) -> bool:
    if not shutil.which("ffmpeg"):
        return False
    subprocess.run(build_mute_command(src, dst, ranges), check=True, capture_output=True)
    return True
