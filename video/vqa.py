"""QA: decode the final audio, report levels, and draw a spectrogram + waveform."""
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
MP4 = "gtnhplanner-zh_CN-promo-1080p.mp4"
WAV = Path("work/qa_audio.wav")

subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", MP4,
                "-ac", "1", "-ar", "48000", str(WAV)], check=True)
with wave.open(str(WAV), "rb") as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

print(f"decoded {len(x)/sr:.2f}s  peak {np.abs(x).max():.3f}  rms {np.sqrt((x**2).mean()):.4f}")
win = sr * 2
print("2s window RMS:")
for i in range(0, len(x) - win, win):
    seg = x[i:i + win]
    bar = "#" * int(np.sqrt((seg ** 2).mean()) * 300)
    print(f"  {i/sr:5.1f}s  {np.sqrt((seg**2).mean()):.4f}  {bar}")

# spectrogram (0-8 kHz), log magnitude
nfft, hop = 2048, 512
frames = (len(x) - nfft) // hop
spec = np.zeros((nfft // 2 + 1, frames), np.float32)
window = np.hanning(nfft).astype(np.float32)
for i in range(frames):
    seg = x[i * hop:i * hop + nfft] * window
    spec[:, i] = np.abs(np.fft.rfft(seg))
spec = 20 * np.log10(spec + 1e-6)
spec = spec[: int(8000 / (sr / nfft))]
img = np.clip((spec + 60) / 60, 0, 1)[::-1]
im = Image.fromarray((img * 255).astype(np.uint8)).resize((1600, 400))
im = im.convert("RGB")
out = Image.new("RGB", (1600, 460), (8, 12, 16))
out.paste(im, (0, 60))
d = ImageDraw.Draw(out)
# waveform strip
wf = x[: frames * hop].reshape(frames, hop)
amp = np.abs(wf).max(axis=1)
for i in range(1600):
    a = amp[int(i / 1600 * frames)]
    d.line([(i, 58), (i, 58 - min(58, a * 58))], fill=(60, 200, 220))
d.text((10, 10), "GTNH Planner zh_CN promo - spectrogram 0-8kHz + waveform", fill=(200, 230, 240))
out.save("work/qa_spectrum.png")
print("wrote work/qa_spectrum.png")
