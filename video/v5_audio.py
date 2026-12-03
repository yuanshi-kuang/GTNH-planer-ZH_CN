"""Soundtrack for the 5-minute introduction: synthesised bed + mod UI sounds + narration."""
from __future__ import annotations

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import v5_script as S  # noqa: E402

SR = 48000
FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
SOUNDS = Path("work/localized/assets/gtnhplanner/sounds")
VO_DIR = Path("work/vo5")

TL = S.build()
SCENES = TL["scenes"]
BYID = {s["id"]: s for s in SCENES}
TOTAL = TL["total"]
N = int(round(TOTAL * SR)) + SR


# ------------------------------------------------------------------ dsp
def osc(freq, n, phase=0.0, kind="sine"):
    t = np.arange(n, dtype=np.float32) / SR
    ph = 2 * np.pi * freq * t + phase
    if kind == "sine":
        return np.sin(ph).astype(np.float32)
    if kind == "tri":
        return (2 / np.pi * np.arcsin(np.sin(ph))).astype(np.float32)
    raise ValueError(kind)


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def band(x, lo, hi, soft=0.35):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f, dtype=np.float32)
    if lo > 0:
        m *= np.clip((f - lo * (1 - soft)) / max(1e-6, lo * soft), 0, 1)
    if hi < SR / 2:
        m *= np.clip(((hi * (1 + soft)) - f) / max(1e-6, hi * soft), 0, 1)
    return np.fft.irfft(X * m, n).astype(np.float32)


def env_ad(n, attack, decay, curve=3.0):
    a = max(1, int(attack * SR))
    d = max(1, n - a)
    out = np.ones(n, np.float32)
    out[:a] = np.linspace(0, 1, a, endpoint=False) ** 0.6
    out[a:] = np.linspace(1, 0, d, endpoint=False) ** curve
    return out


def place(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= buf.shape[0] or gain == 0:
        return
    n = min(len(sig), buf.shape[0] - i)
    if n <= 0:
        return
    buf[i:i + n, 0] += sig[:n] * gain * (1 - max(0.0, pan) * 0.6)
    buf[i:i + n, 1] += sig[:n] * gain * (1 + min(0.0, pan) * 0.6)


# ------------------------------------------------------------------ instruments
def kick(dur=0.34, f0=150, f1=44):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) * np.exp(-t * 7.5) + noise(n, 1) * np.exp(-t * 220) * 0.3)
            .astype(np.float32) * 0.9)


def hat(dur=0.06, decay=70):
    n = int(dur * SR)
    return (band(noise(n, 3), 6000, 15000, 0.5) * np.exp(-np.arange(n) / SR * decay)).astype(np.float32)


def pluck(freq, dur=0.34, bright=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.45 * bright * np.sin(4 * np.pi * freq * t)
         + 0.22 * bright * np.sin(6 * np.pi * freq * t))
    return (s * np.exp(-t * 8) * (1 - np.exp(-t * 300))).astype(np.float32) * 0.5


def pad(freqs, dur, attack=0.9, release=1.4, detune=0.004, level=1.0):
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for f in freqs:
        for k, d in enumerate((-detune, 0.0, detune)):
            v = osc(f * (1 + d), n, phase=1.7 * k) + 0.35 * osc(f * 2 * (1 + d), n, phase=2.1 * k)
            out += v * (0.6 if k != 1 else 1.0)
    out /= (len(freqs) * 3)
    a, r = max(1, int(attack * SR)), max(1, int(release * SR))
    e = np.ones(n, np.float32)
    e[:a] = np.linspace(0, 1, a) ** 1.5
    e[-r:] *= np.linspace(1, 0, r) ** 1.5
    trem = 1 + 0.05 * np.sin(2 * np.pi * 0.21 * np.arange(n) / SR)
    return (out * e * trem * level).astype(np.float32)


def riser(dur=1.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = band(noise(n, 12), 300, 8000, 0.7)
    sweep = np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / dur) ** 2) / SR) * 0.25
    return ((x * 0.8 + sweep) * (t / dur) ** 2.2).astype(np.float32)


def impact(dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (52 + 26 * np.exp(-t * 8)) * t) * np.exp(-t * 2.4)
    hit = band(noise(n, 9), 80, 3000, 0.7) * np.exp(-t * 10) * 0.5
    return (boom * 0.85 + hit).astype(np.float32)


# ------------------------------------------------------------------ music
BPM = 92.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
CHORDS = [("Am", [220.00, 261.63, 329.63], 110.00),
          ("F", [174.61, 220.00, 261.63], 87.31),
          ("C", [196.00, 261.63, 329.63], 130.81),
          ("G", [196.00, 246.94, 293.66], 98.00)]


def chord_at(t):
    return CHORDS[int(t // (BAR * 2)) % 4]


def build_bgm():
    buf = np.zeros((N, 2), np.float32)
    s = {k: v["start"] for k, v in BYID.items()}
    groove = s["s04"] - 1.0          # full groove starts at the NEI chapter
    lift = s["s09"] - 0.5
    breakdown = s["s12"] - 0.5
    rebuild = s["s13"] - 0.5
    outro = s["s14"] - 0.5

    # pads
    t = 0.0
    while t < TOTAL:
        name, notes, root = chord_at(t)
        lvl = 0.26
        if t < groove:
            lvl = 0.20
        elif t < breakdown:
            lvl = 0.30
        elif t < rebuild:
            lvl = 0.22
        else:
            lvl = 0.30
        if t > outro:
            lvl = 0.34
        place(buf, pad(notes, BAR * 2 + 0.5, attack=1.1 if t < 24 else 0.6), t, lvl)
        place(buf, pad([n * 2 for n in notes], BAR * 2 + 0.5, attack=1.0, detune=0.006),
              t, lvl * 0.32, pan=0.35)
        place(buf, pad([n * 2 for n in notes], BAR * 2 + 0.5, attack=1.0, detune=0.006),
              t, lvl * 0.32, pan=-0.35)
        t += BAR * 2

    # bass
    bt = groove
    while bt < outro:
        name, notes, root = chord_at(bt)
        n = int(BEAT * 1.7 * SR)
        place(buf, (osc(root / 2, n) * env_ad(n, 0.004, 1.6, 2.5)).astype(np.float32), bt, 0.26)
        place(buf, (osc(root / 2, n) * env_ad(n, 0.004, 2.0, 3)).astype(np.float32),
              bt + BEAT * 2, 0.18)
        bt += BEAT * 2

    # arpeggio
    at = s["s03"]
    step = BEAT / 2
    k = 0
    while at < TOTAL - 1.0:
        if at >= groove:
            name, notes, root = chord_at(at)
            n = notes[k % len(notes)] * (2 if k % 8 >= 4 else 1)
            g = 0.13
            if at >= lift:
                g = 0.160
            if breakdown <= at < rebuild:
                g = 0.105
            if at >= outro:
                g = 0.150
            place(buf, pluck(n, 0.32, 0.35 + 0.3 * ((k % 4) == 0)), at, g,
                  pan=0.25 if k % 2 else -0.25)
        at += step
        k += 1

    # drums
    dt = groove
    i = 0
    while dt < TOTAL - 1.2:
        quiet = breakdown <= dt < rebuild
        g = 0.16 if quiet else (0.26 if dt >= lift else 0.22)
        if not quiet:
            place(buf, kick(), dt, g)
            place(buf, hat(), dt + BEAT / 2, 0.075, pan=0.2)
            place(buf, hat(0.04, 90), dt + BEAT * 0.25, 0.035, pan=-0.25)
            place(buf, hat(0.04, 90), dt + BEAT * 0.75, 0.035, pan=-0.25)
        else:
            if i % 4 == 0:
                place(buf, hat(0.05, 60), dt, 0.05, pan=0.1)
        dt += BEAT
        i += 1

    # scene-1 clock tick
    ct = 0.8
    while ct < s["s02"]:
        place(buf, hat(0.03, 130), ct, 0.055, pan=-0.3)
        ct += BEAT * 2
    return buf


def build_sfx():
    buf = np.zeros((N, 2), np.float32)
    cache = {}
    Path("work/sfx").mkdir(parents=True, exist_ok=True)

    def snd(name):
        if name not in cache:
            wav = Path("work/sfx") / f"{name.replace('/', '_')}.wav"
            if not wav.exists():
                subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                                "-i", str(SOUNDS / f"{name}.ogg"), "-ac", "1",
                                "-ar", str(SR), str(wav)], check=True)
            with wave.open(str(wav), "rb") as w:
                cache[name] = np.frombuffer(w.readframes(w.getnframes()),
                                            dtype=np.int16).astype(np.float32) / 32768
        return cache[name]

    # chapter transitions: soft whoosh + UI tick
    for sc in SCENES:
        if sc["id"] in ("s00",):
            continue
        prev = [x for x in SCENES if x["start"] < sc["start"] - 0.01]
        if prev and prev[-1]["ch"] != sc["ch"]:
            place(buf, riser(0.9), sc["start"] - 0.9, 0.055)
            place(buf, snd("screen/open2"), sc["start"] + 0.05, 0.10, pan=0.2)

    s = {k: v["start"] for k, v in BYID.items()}
    # highlights
    place(buf, snd("ui/tick1"), s["s04"] + 2.5, 0.10, pan=0.25)
    place(buf, snd("ui/tick2"), s["s05"] + 2.2, 0.10, pan=0.2)
    place(buf, snd("wire/item2"), s["s06"] + 1.8, 0.09, pan=-0.2)
    place(buf, snd("ui/tick3"), s["s07"] + 1.5, 0.09, pan=-0.25)
    place(buf, snd("wire/power1"), s["s08"] + 1.6, 0.10, pan=0.2)
    place(buf, snd("board/pin2"), s["s09"] + 1.6, 0.11, pan=-0.2)
    place(buf, snd("ui/open1"), s["s10"] + 0.1, 0.10, pan=0.3)
    place(buf, snd("ui/click2"), s["s11"] + 1.5, 0.09, pan=0.15)
    place(buf, snd("board/merge2"), s["s12"] + 2.4, 0.10, pan=-0.15)
    place(buf, snd("ui/toggle_on2"), s["s13"] + 1.4, 0.10, pan=0.1)
    place(buf, snd("screen/close3"), s["s14"] + 2.2, 0.10, pan=-0.2)
    # final hits
    place(buf, impact(1.6), s["s01"] + 0.02, 0.22)
    place(buf, impact(1.6), s["s14"] + 0.02, 0.20)
    return buf


def load_vo(key):
    with wave.open(str(VO_DIR / f"{key}.wav"), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def build_vo():
    buf = np.zeros((N, 2), np.float32)
    for sc in SCENES:
        for i, sub in enumerate(sc["subs"]):
            sig = load_vo(f'{sc["id"]}_{i}')
            sig = band(sig, 95, 12500, 0.15)
            peak = np.max(np.abs(sig)) or 1.0
            place(buf, sig / peak * 0.92, sc["start"] + sub["start"], 1.0)
    return buf


def active_rms(x):
    a = np.abs(x)
    sel = a[a > np.percentile(a, 70)]
    return float(np.sqrt(np.mean(sel ** 2) + 1e-12))


def rms(x):
    return float(np.sqrt(np.mean(x ** 2) + 1e-12))


def main():
    bgm = build_bgm()
    sfx = build_sfx()
    vo = build_vo()

    vo = vo * (0.115 / max(active_rms(vo), 1e-6))
    mono = vo.mean(axis=1)
    k = np.ones(int(0.05 * SR), np.float32) / int(0.05 * SR)
    env = np.convolve(np.abs(mono), k, mode="same")
    duck = np.clip(env / 0.05, 0, 1)
    k2 = np.ones(int(0.12 * SR), np.float32) / int(0.12 * SR)
    duck = np.convolve(duck, k2, mode="same")
    duck_gain = (1.0 - 0.78 * duck)[:, None]

    bgm_gain = 0.030 / max(rms(bgm), 1e-6)
    sfx_gain = 0.030 / max(rms(sfx), 1e-6)
    carve = bgm - 0.38 * band(bgm[:, 0], 1100, 4600, 0.4)[:, None]

    mix = carve * bgm_gain * duck_gain + sfx * sfx_gain + vo
    for ch in range(2):
        mix[:, ch] = band(mix[:, ch], 38, 17000, 0.1)
    mix = np.tanh(mix * 1.05) * 0.92
    mix = mix / max(np.max(np.abs(mix)), 1e-9) * 0.89

    fi, fo = int(0.8 * SR), int(2.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5

    out = Path("work/v5_audio.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"wrote {out} {pcm.shape[0]/SR:.2f}s peak {np.max(np.abs(mix)):.3f}")
    print(f"stems: bgm {rms(bgm)*bgm_gain:.4f} sfx {rms(sfx)*sfx_gain:.4f} "
          f"vo {rms(vo):.4f} (active {active_rms(vo):.4f})")
    for sc in SCENES:
        a, b = int(sc["start"] * SR), int(min(TOTAL, sc["start"] + sc["dur"]) * SR)
        print(f'  {sc["id"]} mix {rms(mix[a:b]):.4f} vo {active_rms(vo[a:b]):.4f} '
              f'music {rms(bgm[a:b])*bgm_gain:.4f}')


if __name__ == "__main__":
    main()
