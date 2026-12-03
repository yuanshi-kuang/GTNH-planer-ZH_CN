"""Mux the 5-minute video, write subtitles + contact sheet, and print a report."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import v5_script as S  # noqa: E402
from vtheme import font  # noqa: E402

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
VIDEO = Path("work/v5_raw.mp4")
AUDIO = Path("work/v5_audio.wav")
OUT = Path("gtnhplanner-zh_CN-intro-5min-1080p.mp4")


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        raise SystemExit("failed")
    return r.stdout + r.stderr


def ts(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        s, ms = s + 1, 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    # guard: the soundtrack must be newer than the timeline it was built from,
    # otherwise the muxed file ends up with narration from a different cut
    tl_deps = [Path("work/vo5/timing.json"), Path("video/v5_script.py")]
    newest = max(p.stat().st_mtime for p in tl_deps if p.exists())
    if AUDIO.stat().st_mtime < newest:
        raise SystemExit("work/v5_audio.wav is older than the timeline — run video/v5_audio.py first")

    info = run([FFMPEG, "-y", "-hide_banner", "-i", str(VIDEO), "-i", str(AUDIO),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart", str(OUT)])
    print("muxed", OUT, round(OUT.stat().st_size / 1e6, 1), "MB")
    for l in info.splitlines():
        if any(k in l for k in ("Duration:", "Stream #0:", "Stream #1:")):
            print(" ", l.strip())

    data = S.build()
    lines, n = [], 0
    for sc in data["scenes"]:
        for sub in sc["subs"]:
            n += 1
            a = sc["start"] + sub["start"]
            b = a + sub["dur"]
            lines.append(f"{n}\n{ts(a)} --> {ts(b)}\n{sub['text']}\n")
    srt = Path("gtnhplanner-zh_CN-intro.srt")
    srt.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", srt, len(lines), "cues")

    # contact sheet, one frame per scene
    times = [sc["start"] + sc["dur"] * 0.62 for sc in data["scenes"]]
    cols, thumb, pad, head = 4, (440, 248), 12, 30
    rows = (len(times) + cols - 1) // cols
    W = cols * thumb[0] + pad * (cols + 1)
    H = rows * (thumb[1] + head) + pad * (rows + 1)
    sheet = Image.new("RGB", (W, H), (10, 13, 18))
    d = ImageDraw.Draw(sheet)
    f = font(17, "semi")
    tmp = Path("work/sheet5")
    tmp.mkdir(parents=True, exist_ok=True)
    for i, (t, sc) in enumerate(zip(times, data["scenes"])):
        png = tmp / f"f{i:02d}.png"
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}",
                        "-i", str(OUT), "-frames:v", "1", str(png)], check=True)
        im = Image.open(png).convert("RGB").resize(thumb, Image.LANCZOS)
        cx = pad + (i % cols) * (thumb[0] + pad)
        cy = pad + (i // cols) * (thumb[1] + head + pad)
        d.text((cx + 2, cy + 5), f'{sc["ch"]:02d} {sc["chapter"]}  {t:5.0f}s', font=f,
               fill=(120, 225, 245))
        sheet.paste(im, (cx, cy + head))
    sheet.save("gtnhplanner-zh_CN-intro-storyboard.png")
    print("wrote contact sheet", sheet.size)


if __name__ == "__main__":
    main()
