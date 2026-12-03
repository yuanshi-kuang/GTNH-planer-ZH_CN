"""Synthesise the 5-minute narration (one file per sentence)."""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vtts  # noqa: E402
import v5_script as S  # noqa: E402

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
VOICE = "zh-CN-YunxiNeural"
RATE = "+5%"
OUT = Path("work/vo5")


def dur_of(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timing = {}
    seen = {}
    for scene_id, text in S.NARR:
        i = seen.get(scene_id, 0)
        seen[scene_id] = i + 1
        key = f"{scene_id}_{i}"
        mp3, wav = OUT / f"{key}.mp3", OUT / f"{key}.wav"
        if not mp3.exists() or mp3.stat().st_size < 2000:
            data = vtts.synth(text, voice=VOICE, rate=RATE, pitch="+0Hz")
            mp3.write_bytes(data)
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp3),
                        "-ac", "1", "-ar", "48000", str(wav)], check=True)
        d = dur_of(wav)
        timing[key] = {"text": text, "dur": round(d, 3)}
        print(f"{key:8s} {d:5.2f}s  {text}", flush=True)
    (OUT / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    print("sentences", len(timing), "speech", round(sum(v["dur"] for v in timing.values()), 1), "s")


if __name__ == "__main__":
    main()
