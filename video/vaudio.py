"""Build the promo soundtrack: synthesised bed + real mod UI sounds + narration.

Outputs work/audio_mix.wav (48 kHz stereo) and prints a section-level level report.
"""
from __future__ import annotations

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import vplan  # noqa: E402

SR = 48000
FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
SOUNDS = Path("work/localized/assets/gtnhplanner/sounds")
VO_DIR = Path("work/vo")

TL = vplan.build()
SCENES = {s["id"]: s for s in TL["scenes"]}
TOTAL = TL["total"]
N = int(round(TOTAL * SR)) + SR  # one extra second of tail


# ------------------------------------------------------------------ dsp utils
def env_ad(n: int, attack: float, decay: float, curve: float = 3.0) -> np.ndarray:
    a = max(1, int(attack * SR))
    d = max(1, n - a)
    out = np.ones(n, np.float32)
    out[:a] = np.linspace(0, 1, a, endpoint=False) ** 0.6
    out[a:] = (np.linspace(1, 0, d, endpoint=False) ** curve)
    return out


def osc(freq, n: int, phase: float = 0.0, kind: str = "sine") -> np.ndarray:
    t = np.arange(n, dtype=np.float32) / SR
    ph = 2 * np.pi * freq * t + phase
    if kind == "sine":
        return np.sin(ph).astype(np.float32)
    if kind == "tri":
        return (2 / np.pi * np.arcsin(np.sin(ph))).astype(np.float32)
    if kind == "saw":
        return (2 * ((freq * t + phase / (2 * np.pi)) % 1.0) - 1).astype(np.float32)
    raise ValueError(kind)


def noise(n: int, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n).astype(np.float32)


def band(x: np.ndarray, lo: float, hi: float, soft: float = 0.35) -> np.ndarray:
    """FFT band-pass with smooth raised-cosine edges."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f, dtype=np.float32)
    if lo > 0:
        m *= np.clip((f - lo * (1 - soft)) / max(1e-6, lo * soft), 0, 1)
    if hi < SR / 2:
        m *= np.clip(((hi * (1 + soft)) - f) / max(1e-6, hi * soft), 0, 1)
    return np.fft.irfft(X * m, n).astype(np.float32)


def place(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0, pan: float = 0.0):
    """Mix a mono signal into a stereo buffer at time `at` (seconds)."""
    i = int(at * SR)
    if i >= buf.shape[0] or gain == 0:
        return
    n = min(len(sig), buf.shape[0] - i)
    if n <= 0:
        return
    l = gain * (1 - max(0.0, pan) * 0.6)
    r = gain * (1 + min(0.0, pan) * 0.6)
    buf[i:i + n, 0] += sig[:n] * l
    buf[i:i + n, 1] += sig[:n] * r


# ------------------------------------------------------------------ instruments
def kick(dur=0.34, f0=150, f1=44) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7.5)
    click = noise(n, 1) * np.exp(-t * 220) * 0.35
    return (body + click).astype(np.float32) * 0.9


def hat(dur=0.06, decay=70) -> np.ndarray:
    n = int(dur * SR)
    x = noise(n, 3)
    x = band(x, 6000, 15000, 0.5)
    return (x * np.exp(-np.arange(n) / SR * decay)).astype(np.float32)


def snare(dur=0.22) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = band(noise(n, 5), 900, 6000, 0.6) * np.exp(-t * 22)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40) * 0.4
    return (x * 0.7 + tone).astype(np.float32)


def pluck(freq, dur=0.32, bright=0.5) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t)
    s += 0.45 * bright * np.sin(2 * np.pi * freq * 2 * t)
    s += 0.22 * bright * np.sin(2 * np.pi * freq * 3 * t)
    s += 0.10 * bright * np.sin(2 * np.pi * freq * 4 * t)
    e = np.exp(-t * 9) * (1 - np.exp(-t * 300))
    return (s * e).astype(np.float32) * 0.5


def pad(freqs, dur, attack=0.8, release=1.2, detune=0.004) -> np.ndarray:
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for f in freqs:
        for k, d in enumerate((-detune, 0.0, detune)):
            v = osc(f * (1 + d), n, phase=1.7 * k)
            v += 0.35 * osc(f * 2 * (1 + d), n, phase=2.1 * k)
            out += v * (0.6 if k != 1 else 1.0)
    out /= (len(freqs) * 3)
    a = max(1, int(attack * SR))
    r = max(1, int(release * SR))
    e = np.ones(n, np.float32)
    e[:a] = np.linspace(0, 1, a) ** 1.5
    e[-r:] *= np.linspace(1, 0, r) ** 1.5
    trem = 1 + 0.05 * np.sin(2 * np.pi * 0.23 * np.arange(n) / SR)
    return (out * e * trem).astype(np.float32)


def impact(dur=2.2) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (52 + 26 * np.exp(-t * 8)) * t) * np.exp(-t * 2.2)
    hit = band(noise(n, 9), 80, 3000, 0.7) * np.exp(-t * 9) * 0.5
    return (boom * 0.9 + hit).astype(np.float32)


def riser(dur=1.6) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = noise(n, 12)
    x = band(x, 300, 8000, 0.7)
    sweep = np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / dur) ** 2) / SR) * 0.25
    e = (t / dur) ** 2.2
    return ((x * 0.8 + sweep) * e).astype(np.float32)


def sub_hit(dur=1.2) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 48 * t) * np.exp(-t * 3.2)).astype(np.float32)


# ------------------------------------------------------------------ music
BPM = 100.0
BEAT = 60.0 / BPM
BAR = BEAT * 4

# A minor: Am - F - C - G, two bars each
CHORDS = [
    ("Am", [220.00, 261.63, 329.63], 110.00),
    ("F", [174.61, 220.00, 261.63], 87.31),
    ("C", [196.00, 261.63, 329.63], 130.81),
    ("G", [196.00, 246.94, 293.66], 98.00),
]


def chord_at(t: float):
    idx = int(t // (BAR * 2)) % len(CHORDS)
    return CHORDS[idx]


def build_bgm() -> np.ndarray:
    buf = np.zeros((N, 2), np.float32)
    s1 = SCENES["s1"]["start"] + SCENES["s1"]["dur"]
    s2 = SCENES["s2"]["start"] + SCENES["s2"]["dur"]
    s3 = SCENES["s3"]["start"] + SCENES["s3"]["dur"]
    s5 = SCENES["s5"]["start"] + SCENES["s5"]["dur"]
    s7 = SCENES["s7"]["start"]

    # --- pads, continuous
    t = 0.0
    while t < TOTAL:
        name, notes, root = chord_at(t)
        dur = BAR * 2
        level = 0.20 if t < s1 else (0.30 if t < s7 else 0.34)
        p = pad(notes, dur + 0.4, attack=1.0 if t < s1 else 0.5, release=1.0)
        place(buf, p, t, level, pan=0.0)
        # wide layer, one octave up, quieter
        p2 = pad([n * 2 for n in notes], dur + 0.4, attack=0.9, release=1.0, detune=0.006)
        place(buf, p2, t, level * 0.45, pan=0.35)
        place(buf, p2[::-1][::-1], t, level * 0.45, pan=-0.35)
        t += dur

    # --- bass pulse
    bt = 0.0
    while bt < TOTAL:
        if bt >= s1:
            name, notes, root = chord_at(bt)
            g = 0.30 if bt < s2 else 0.42
            b = osc(root / 2, int(BEAT * 1.6 * SR)) * env_ad(int(BEAT * 1.6 * SR), 0.004, 1.5, 2.5)
            place(buf, b.astype(np.float32), bt, g)
            b2 = osc(root / 2, int(BEAT * 0.8 * SR)) * env_ad(int(BEAT * 0.8 * SR), 0.004, 2.0, 3)
            place(buf, b2.astype(np.float32), bt + BEAT * 2.5, g * 0.7)
        bt += BEAT * 2

    # --- arpeggio
    at = s2 - 1.2
    step = BEAT / 2
    k = 0
    while at < TOTAL - 0.6:
        if at >= 0:
            name, notes, root = chord_at(at)
            n = notes[k % len(notes)] * (2 if k % 8 >= 4 else 1)
            g = 0.16 if at < s3 else 0.20
            if s7 < at < s7 + 1.2:
                g *= 0.8
            pl = pluck(n, 0.30, 0.35 + 0.3 * ((k % 4) == 0))
            place(buf, pl, at, g, pan=0.25 if k % 2 else -0.25)
        at += step
        k += 1

    # --- drums from scene 3
    dt = s3 - 0.0
    beat_i = 0
    while dt < TOTAL - 0.8:
        rel = dt
        if rel >= s3:
            place(buf, kick(), rel, 0.30 if rel < s5 else 0.34)
            place(buf, hat(), rel + BEAT / 2, 0.10, pan=0.2)
            place(buf, hat(0.04, 90), rel + BEAT * 0.25, 0.05, pan=-0.25)
            place(buf, hat(0.04, 90), rel + BEAT * 0.75, 0.05, pan=-0.25)
            if beat_i % 8 == 4:
                place(buf, snare(), rel, 0.14)
        dt += BEAT
        beat_i += 1

    # --- tension layer in scene 1: clock tick
    ct = 0.0
    while ct < s1 - 0.2:
        place(buf, hat(0.03, 120), ct, 0.09, pan=-0.3)
        ct += BEAT

    return buf


def build_sfx() -> np.ndarray:
    buf = np.zeros((N, 2), np.float32)
    cache = {}

    def snd(name: str) -> np.ndarray:
        if name not in cache:
            src = SOUNDS / f"{name}.ogg"
            out = Path("work/sfx") / f"{name.replace('/', '_')}.wav"
            out.parent.mkdir(parents=True, exist_ok=True)
            if not out.exists():
                subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                                "-i", str(src), "-ac", "1", "-ar", str(SR), str(out)],
                               check=True)
            with wave.open(str(out), "rb") as w:
                data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            cache[name] = (data.astype(np.float32) / 32768.0)
        return cache[name]

    s = {k: v["start"] for k, v in SCENES.items()}
    d = {k: v["dur"] for k, v in SCENES.items()}

    # scene 1 -> 2 transition
    place(buf, riser(1.4), s["s2"] - 1.4, 0.20)
    place(buf, impact(), s["s2"] - 0.05, 0.55)
    place(buf, snd("screen/open3"), s["s2"] + 0.05, 0.30)

    # scene 3: cards drop, wires snap, panel opens
    for i, off in enumerate((0.35, 1.05, 1.75)):
        place(buf, snd(f"board/place{2 + i}"), s["s3"] + off, 0.34, pan=-0.2 + i * 0.2)
    place(buf, snd("wire/item1"), s["s3"] + 2.4, 0.26, pan=-0.1)
    place(buf, snd("wire/snap2"), s["s3"] + 2.85, 0.22, pan=0.15)
    place(buf, snd("ui/open2"), s["s3"] + 3.95, 0.24, pan=0.3)

    # scene 4: dial ticks + count ups
    for i in range(6):
        place(buf, snd(f"dial/tier{1 + i % 5}"), s["s4"] + 0.65 + i * 0.16, 0.13, pan=-0.3)
    for i in range(3):
        place(buf, snd(f"ui/tick{1 + i}"), s["s4"] + 1.5 + i * 0.35, 0.16, pan=0.25)
    place(buf, snd("ui/click3"), s["s4"] + 1.05, 0.12, pan=-0.3)

    # scene 5: power rows
    place(buf, riser(0.9), s["s5"] - 0.9, 0.14)
    for i in range(4):
        place(buf, snd(f"wire/power{1 + i}"), s["s5"] + 0.4 + i * 0.28, 0.16, pan=-0.2 + i * 0.12)

    # scene 6: stat cards land
    place(buf, impact(1.2), s["s6"] - 0.04, 0.30)
    for i in range(4):
        place(buf, snd(f"board/pin{1 + i}"), s["s6"] + 0.9 + i * 0.22, 0.22, pan=-0.3 + i * 0.2)
    place(buf, snd("board/merge2"), s["s6"] + 2.3, 0.20, pan=0.1)

    # scene 7: chinese words land
    for i in range(5):
        place(buf, snd(f"wire/snap{1 + i}"), s["s7"] + 2.1 + i * 0.16, 0.16, pan=0.2)
    place(buf, snd("screen/open1"), s["s7"] + 1.2, 0.16, pan=0.35)

    # scene 8: final
    place(buf, riser(1.1), s["s8"] - 1.1, 0.22)
    place(buf, impact(), s["s8"] + 0.02, 0.42)
    place(buf, sub_hit(), s["s8"] + 0.02, 0.35)
    for i in range(3):
        place(buf, snd(f"ui/toggle_on{1 + i}"), s["s8"] + 1.5 + i * 0.3, 0.16, pan=-0.2 + i * 0.2)
    place(buf, snd("screen/close2"), s["s8"] + 3.3, 0.24)

    return buf


# ------------------------------------------------------------------ narration
def load_vo(key: str) -> np.ndarray:
    with wave.open(str(VO_DIR / f"{key}.wav"), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.astype(np.float32) / 32768.0


def build_vo() -> np.ndarray:
    buf = np.zeros((N, 2), np.float32)
    for sc in TL["scenes"]:
        sig = load_vo(sc["id"])
        sig = band(sig, 95, 12500, 0.15)
        peak = np.max(np.abs(sig)) or 1.0
        sig = sig / peak * 0.92
        place(buf, sig, sc["vo_start"], 1.0, pan=0.0)
    return buf


def active_rms(x: np.ndarray) -> float:
    """RMS of the loud half of the signal (ignores gaps between words)."""
    a = np.abs(x)
    thresh = np.percentile(a, 70)
    sel = a[a > thresh]
    return float(np.sqrt(np.mean(sel ** 2) + 1e-12))


# ------------------------------------------------------------------ mix
def rms(x):
    return float(np.sqrt(np.mean(x ** 2) + 1e-12))


def main():
    bgm = build_bgm()
    sfx = build_sfx()
    vo = build_vo()

    # level staging: speech clearly on top, music bed ~14 dB below it
    vo_gain = 0.115 / max(active_rms(vo), 1e-6)
    vo = vo * vo_gain
    mono_vo = vo.mean(axis=1)

    # duck the music under the narration
    win = int(0.05 * SR)
    k = np.ones(win, np.float32) / win
    envv = np.convolve(np.abs(mono_vo), k, mode="same")
    duck = np.clip(envv / 0.05, 0, 1)
    k2 = np.ones(int(0.10 * SR), np.float32) / int(0.10 * SR)
    duck = np.convolve(duck, k2, mode="same")
    duck_gain = (1.0 - 0.80 * duck)[:, None]

    bgm_gain = 0.032 / max(rms(bgm), 1e-6)
    sfx_gain = 0.038 / max(rms(sfx), 1e-6)

    # carve a little presence band out of the music so the voice sits on top
    bgm_carved = bgm - 0.38 * band(bgm[:, 0], 1100, 4600, 0.4)[:, None]
    bgm_carved[:, 1] = bgm[:, 1] - 0.38 * band(bgm[:, 1], 1100, 4600, 0.4)

    mix = bgm_carved * bgm_gain * duck_gain + sfx * sfx_gain + vo
    for ch in range(2):
        mix[:, ch] = band(mix[:, ch], 38, 17000, 0.1)
    # soft limiter
    mix = np.tanh(mix * 1.05) * 0.92
    peak = np.max(np.abs(mix))
    mix = mix / max(peak, 1e-9) * 0.89

    # fade in / out
    fi = int(0.35 * SR)
    fo = int(1.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5

    out = Path("work/audio_mix.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

    print(f"wrote {out}  {pcm.shape[0]/SR:.2f}s  peak={np.max(np.abs(mix)):.3f}")
    print(f"stems: bgm {rms(bgm)*bgm_gain:.4f}  sfx {rms(sfx)*sfx_gain:.4f}  vo {rms(vo):.4f}"
          f"  (vo active {active_rms(vo):.4f})")
    for sc in TL["scenes"]:
        a, b = int(sc["start"] * SR), int((sc["start"] + sc["dur"]) * SR)
        print(f'  {sc["id"]}: mix {rms(mix[a:b]):.4f} | vo-active {active_rms(vo[a:b]):.4f} | '
              f'music {(rms(bgm[a:b])*bgm_gain):.4f} | duck {(1 - duck_gain[a:b].mean()):.2f}')
    print("music vs voice:", round(20 * np.log10((rms(bgm) * bgm_gain) / max(rms(vo), 1e-9)), 1),
          "dB")


if __name__ == "__main__":
    main()
