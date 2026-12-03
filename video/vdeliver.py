"""Mux video + audio, emit subtitles, contact sheet and a QA report."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import vplan  # noqa: E402
from vtheme import font, with_a  # noqa: E402

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
OUT = Path("gtnhplanner-zh_CN-promo-1080p.mp4")
VIDEO = Path("work/video_raw.mp4")
AUDIO = Path("work/audio_mix.wav")


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit(f"failed: {' '.join(map(str, args))}")
    return r.stdout + r.stderr


def mux():
    info = run([FFMPEG, "-y", "-hide_banner", "-i", str(VIDEO), "-i", str(AUDIO),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart", str(OUT)])
    print("muxed ->", OUT)
    return info


def srt():
    data = vplan.build()
    lines = []
    for i, sc in enumerate(data["scenes"], 1):
        a, b = sc["vo_start"], sc["vo_start"] + sc["vo_dur"]
        lines.append(f"{i}\n{ts(a)} --> {ts(b)}\n{sc['vo']}\n")
    p = Path("gtnhplanner-zh_CN-promo.srt")
    p.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", p)


def ts(t: float) -> str:
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        s, ms = s + 1, 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def contact_sheet(times, cols=4, thumb=(480, 270)):
    rows = (len(times) + cols - 1) // cols
    pad, head = 16, 34
    W = cols * thumb[0] + pad * (cols + 1)
    H = rows * (thumb[1] + head) + pad * (rows + 1)
    sheet = Image.new("RGB", (W, H), (10, 14, 19))
    d = ImageDraw.Draw(sheet)
    f = font(18, "semi")
    tmp = Path("work/sheet")
    tmp.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(times):
        png = tmp / f"f{i:02d}.png"
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{t:.3f}", "-i", str(OUT), "-frames:v", "1", str(png)],
                       check=True)
        im = Image.open(png).convert("RGB").resize(thumb, Image.LANCZOS)
        cx = pad + (i % cols) * (thumb[0] + pad)
        cy = pad + (i // cols) * (thumb[1] + head + pad)
        d.text((cx + 4, cy + 6), f"{t:5.1f}s", font=f, fill=(150, 220, 235))
        sheet.paste(im, (cx, cy + head))
    out = Path("work/contact_sheet.png")
    sheet.save(out)
    print("wrote", out)


def report(info: str):
    keep = [l for l in info.splitlines()
            if any(k in l for k in ("Duration", "Stream #", "Video:", "Audio:", "bitrate"))]
    txt = "\n".join(keep[:12])
    print(txt)
    size = OUT.stat().st_size / 1e6
    print(f"file size {size:.1f} MB")


if __name__ == "__main__":
    info = mux()
    srt()
    report(info)
    times = [2, 5.5, 8.5, 12, 16, 19.5, 25, 28, 33, 37, 42, 48, 51, 56, 58.5]
    contact_sheet(times)
