"""Synthesise the narration lines and measure their durations.

Outputs work/vo/*.wav (48 kHz mono) and work/vo/timing.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vtts  # noqa: E402

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
VOICE = "zh-CN-YunxiNeural"
RATE = "+8%"

# id, text spoken in that scene
LINES = [
    ("s1", "在 GTNH 里搭产线，你还在拿计算器一格格硬算吗？"),
    ("s2", "GTNH 规划器，现在有中文汉化版了。"),
    ("s3", "把配方拖到棋盘上，连成产线，剩下的交给它算。"),
    ("s4", "抽屉上设一个速率，机器数量、超频、耗时，立刻出结果。"),
    ("s5", "耗电、电流、电压等级，电力也一并算清楚。"),
    ("s6", "一千二百多条界面词条，四百多个机器名，全部中文化。"),
    ("s7", "内部标识零改动，老规划照常打开，装上去就是中文。"),
    ("s8", "下载，替换，重启，开玩。"),
]

OUT = Path("work/vo")


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timing = {}
    for key, text in LINES:
        mp3 = OUT / f"{key}.mp3"
        wav = OUT / f"{key}.wav"
        if not mp3.exists() or mp3.stat().st_size < 2000:
            data = vtts.synth(text, voice=VOICE, rate=RATE, pitch="+0Hz")
            mp3.write_bytes(data)
            print(f"synth {key}: {len(data)} bytes", flush=True)
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)],
                       check=True)
        dur = wav_duration(wav)
        timing[key] = {"text": text, "duration": round(dur, 3)}
        print(f"  {key}: {dur:.2f}s  {text}", flush=True)
    (OUT / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    print("total speech:", round(sum(v["duration"] for v in timing.values()), 2), "s")


if __name__ == "__main__":
    main()
