"""Frame renderer for the GTNH Planner zh_CN promo (1920x1080, 30 fps).

Usage:
    python video/vrender.py --preview 1.2,7.5,15     # PNG stills
    python video/vrender.py --render                # full video -> work/video_raw.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import *  # noqa: F401,F403
import vtheme as T
import vplan

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
ASSETS = Path("work/localized/assets/gtnhplanner")
TIMELINE = vplan.build()
SCENES = TIMELINE["scenes"]
TOTAL = TIMELINE["total"]


# ------------------------------------------------------------------ helpers
def label(dst, x, y, text, size, weight="body", color=C_TEXT, tracking=0.0,
          alpha=1.0, anchor="left"):
    place(dst, sprite(text, size, weight, color, tracking), x, y, alpha, anchor)


def num(dst, x, y, text, size, color=C_TEXT, weight="display", tracking=0.0,
        alpha=1.0, anchor="left"):
    """Uncached text (for counters)."""
    f = font(size, weight)
    place(dst, text_sprite(text, f, color, tracking), x, y, alpha, anchor)


def glow_text(dst, x, y, text, size, color, glow_color, weight="display",
              tracking=0.0, alpha=1.0, radius=16, glow_a=0.55, anchor="left"):
    f = font(size, weight)
    sp = text_sprite(text, f, color, tracking)
    g = sp.filter(ImageFilter.GaussianBlur(radius))
    ga = Image.new("RGBA", g.size, with_a(glow_color, 255))
    ga.putalpha(g.getchannel("A").point(lambda v: int(v * glow_a)))
    if anchor == "center":
        x0 = x - sp.width / 2
        y0 = y - sp.height / 2
    else:
        x0, y0 = x, y - sp.height / 2
    place(dst, ga, x0 + sp.width / 2, y0 + sp.height / 2, alpha)
    place(dst, sp, x, y, alpha, anchor)


def fade_rise(dst, text, size, weight, color, x, y, progress, tracking=0.0,
              anchor="left", dy=26.0, base=0.55, glow_color=None, glow_a=0.3, glow_r=16):
    """Fade + rise entrance: never shows sliced glyphs, reads well on a cut."""
    p = clamp01(progress)
    a = min(1.0, base + (1 - base) * p ** 0.7)
    off = dy * (1 - ease_out(p))
    f = font(size, weight)
    sp = text_sprite(text, f, color, tracking)
    px = x - sp.width / 2 if anchor == "center" else x
    if glow_color is not None:
        pad = int(glow_r * 2) + 4
        big = Image.new("RGBA", (sp.width + 2 * pad, sp.height + 2 * pad), (0, 0, 0, 0))
        big.paste(sp, (pad, pad))
        g = big.filter(ImageFilter.GaussianBlur(glow_r))
        ga = Image.new("RGBA", g.size, with_a(glow_color, 255))
        ga.putalpha(g.getchannel("A").point(lambda v: int(v * glow_a)))
        place(dst, ga, px + sp.width / 2, y + off, a)
    place(dst, sp, px, y + off, a, anchor="left")


def count(t, t0, dur, start, end, ease=ease_out):
    p = ramp(t, t0, t0 + dur)
    return start + (end - start) * ease(p)


def group_offset(t, t0, dur, dx=0, dy=40):
    p = ramp(t, t0, t0 + dur)
    e = ease_out(p)
    return dx * (1 - e), dy * (1 - e), p


def masked_reveal(dst, text, size, weight, color, x, y, progress, tracking=0.0,
                  anchor="left", dy=0.0, alpha=1.0, glow_color=None, glow_a=0.5,
                  glow_r=16):
    """Slide-up-and-in reveal clipped from the bottom."""
    f = font(size, weight)
    sp = text_sprite(text, f, color, tracking)
    p = clamp01(progress)
    if p <= 0:
        return
    h = max(1, int(sp.height * p))
    alpha = alpha * (0.35 + 0.65 * p ** 0.5)
    crop = sp.crop((0, sp.height - h, sp.width, sp.height))
    if anchor == "center":
        px = x - sp.width / 2
    else:
        px = x
    py = y - sp.height / 2 + (sp.height - h) + dy * (1 - ease_out(p))
    if glow_color is not None:
        pad = int(glow_r * 2) + 4
        big = Image.new("RGBA", (sp.width + 2 * pad, sp.height + 2 * pad), (0, 0, 0, 0))
        big.paste(sp, (pad, pad))
        g = big.filter(ImageFilter.GaussianBlur(glow_r))
        g = g.crop((0, pad + sp.height - h, g.width, g.height))
        ga = Image.new("RGBA", g.size, with_a(glow_color, 255))
        ga.putalpha(g.getchannel("A").point(
            lambda v: int(v * glow_a * (0.25 + 0.75 * clamp01(progress)))))
        ga = T._with_alpha(ga, int(255 * clamp01(alpha)))
        gx = int(round(px - pad))
        gy = int(round(py - pad + pad + sp.height - h))
        if ga.mode != "RGBA":
            ga = ga.convert("RGBA")
        dst.alpha_composite(ga, (gx, gy))
    place(dst, crop, px + sp.width / 2, py + h / 2, alpha)


def px_icon(path, size, mode=None):
    im = Image.open(path).convert("RGBA")
    if mode is None:
        mode = Image.NEAREST if size >= max(im.size) else Image.LANCZOS
    return im.resize((size, size), mode)


_icon_cache = {}


def icon_cached(path, size, mode=None):
    key = (str(path), size)
    if key not in _icon_cache:
        _icon_cache[key] = px_icon(path, size, mode)
    return _icon_cache[key]


def machine_icon(name, size):
    return icon_cached(ASSETS / "textures" / "structures" / f"{name}.png", size)


def item_icon(idx, size):
    return icon_cached(ASSETS / "textures" / "circuits" / f"{idx}.png", size)


def bevel_panel(dst, x, y, w, h, radius=16, fill=(13, 20, 27, 255), border_a=55,
                accent=None, border=None):
    panel(dst, x, y, w, h, fill=fill, border=border or C_LINE, border_a=border_a,
          radius=radius, width=2, shadow=True, glow_a=0.05 if accent else 0.0)
    # top highlight
    d = ImageDraw.Draw(dst)
    d.line([(x + radius, y + 1), (x + w - radius, y + 1)], fill=(255, 255, 255, 18), width=1)
    if accent:
        d.rounded_rectangle((x, y, x + 5, y + h), radius=2, fill=with_a(accent, 220))


def dot_grid(dst, x, y, w, h, step=30, color=C_LINE, a=26):
    layer = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for gx in range(step // 2, int(w), step):
        for gy in range(step // 2, int(h), step):
            d.point((gx, gy), fill=with_a(color, a))
    dst.alpha_composite(layer, (int(x), int(y)))


def wire(dst, p0, p1, t, color=C_LINE, alpha=1.0, width=3, phase=None, glow_a=0.4):
    """Curved connection with a flowing dashed overlay."""
    mx = (p0[0] + p1[0]) / 2
    pts = bezier(p0, (mx, p0[1]), (mx, p1[1]), p1, 48)
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(pts, fill=with_a(color, int(70 * alpha)), width=width + 2, joint="curve")
    g = layer.filter(ImageFilter.GaussianBlur(8))
    g.putalpha(g.getchannel("A").point(lambda v: int(v * glow_a)))
    dst.alpha_composite(g)
    dst.alpha_composite(layer)
    flow = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(flow)
    ph = (t * 140 if phase is None else phase) % 26
    dashed_polyline(fd, pts, with_a(color, int(235 * alpha)), width=width, dash=12, gap=14,
                    phase=ph)
    dst.alpha_composite(flow)


def scan_sweep(dst, x, y, h, width=140, color=C_LINE, alpha=0.5):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(width):
        a = int(alpha * 255 * (1 - i / width))
        d.line([(x - i, y), (x - i, y + h)], fill=with_a(color, a), width=1)
    d.line([(x, y), (x, y + h)], fill=with_a(color, int(255 * min(1, alpha * 2))), width=3)
    dst.alpha_composite(layer)


def flash_overlay(dst, amount, color=C_WHITE):
    if amount <= 0.002:
        return
    layer = Image.new("RGBA", dst.size, with_a(color, int(255 * clamp01(amount))))
    dst.alpha_composite(layer)


def scene_flash(t, dur, at=0.0, strength=0.5, decay=0.16, color=C_WHITE):
    d = t - at
    if 0 <= d < decay:
        flash_overlay(dst_global[0], strength * (1 - d / decay) ** 2, color)


dst_global = [None]


def hud(dst_frame, t):
    layer = Image.new("RGBA", dst_frame.size, (0, 0, 0, 0))
    label(layer, 120, 1032, "GTNH PLANNER", 17, "semi", C_MUTED, tracking=6, alpha=0.55)
    label(layer, 120 + text_width("GTNH PLANNER", font(17, "semi"), 6) + 16, 1032,
          "zh_CN", 17, "semi", C_LINE, tracking=6, alpha=0.8)
    label(layer, W - 120, 1032, "0.2.0-beta.3", 17, "semi", C_MUTED, tracking=4, alpha=0.55,
          anchor="right")
    p = clamp01(t / TOTAL)
    d = ImageDraw.Draw(layer)
    d.line([(0, H - 1), (W * p, H - 1)], fill=with_a(C_LINE, 170), width=2)
    d.line([(W * p, H - 1), (W, H - 1)], fill=(40, 60, 70, 120), width=2)
    dst_frame.alpha_composite(layer)


# ------------------------------------------------------------------ scenes
def scene1(dst, t, dur):
    """Pain: still doing it by hand."""
    # scrolling number columns
    rng = random.Random(7)
    cols = 8
    for c in range(cols):
        x = 90 + c * 236
        speed = 34 + (c % 3) * 12
        off = (t * speed + c * 137) % 240
        for row in range(-1, 7):
            y = 100 + row * 240 + off - 240
            if y < -60 or y > H + 20:
                continue
            v = (c * 7 + row * 13) % 97
            txt = f"{v:3d} ×{1 + (v % 9)}"
            label(dst, x, y, txt, 26, "regular", (120, 150, 168), tracking=1, alpha=0.22)

    # left block
    p0 = ramp(t, 0.15, 0.75)
    masked_reveal(dst, "1.7.10 · GREGTECH · NEW HORIZONS", 22, "semi", C_LINE, 132, 300,
                  p0, tracking=7, alpha=0.85)
    masked_reveal(dst, "还在手算", 126, "display", C_TEXT, 128, 400, ramp(t, 0.35, 1.05),
                 tracking=2)
    masked_reveal(dst, "产线吗？", 126, "display", C_TEXT, 128, 540, ramp(t, 0.5, 1.2),
                 tracking=2)
    p = ramp(t, 1.5, 2.2)
    label(dst, 136, 646, "配方、机器、电力……一张表算到天亮", 38, "body", C_MUTED,
          tracking=1, alpha=p)
    # red underline sweep under the headline
    p = ramp(t, 1.1, 1.9)
    d = ImageDraw.Draw(dst)
    if p > 0:
        d.rectangle((128, 604, 128 + 560 * ease_out(p), 610), fill=with_a(C_RED, 210))

    # right: manual timer panel
    px, py, pw, ph = 1210, 300, 560, 400
    pa = ramp(t, 0.9, 1.6)
    if pa > 0:
        bevel_panel(dst, px, py, pw, ph, accent=C_RED, border=C_RED, border_a=70)
        label(dst, px + 28, py + 42, "手动计算", 26, "semi", C_MUTED, tracking=4, alpha=pa)
        d = ImageDraw.Draw(dst)
        d.line([(px + 28, py + 62), (px + pw - 28, py + 62)], fill=(60, 70, 80, 120), width=1)
        secs = 2 * 3600 + 47 * 60 + 12 + int(t * 97)
        hh, mm, ss = secs // 3600, (secs // 60) % 60, secs % 60
        num(dst, px + 28, py + 140, f"{hh:02d}:{mm:02d}:{ss:02d}", 84, C_RED, "display",
            alpha=pa)
        label(dst, px + 30, py + 196, "手算耗时 · 越算越乱", 24, "body", C_MUTED, alpha=pa)
        # rows of shaky maths
        rows = ["64 × 8 = 512", "8192 / 512 = 16", "×1.8 超频 = ?", "电压等级 = ?"]
        for i, r in enumerate(rows):
            ya = py + 246 + i * 38
            label(dst, px + 30, ya, r, 26, "regular", (150, 175, 190), alpha=pa * 0.8)
            if i == 3:
                d.line([(px + 30, ya + 2), (px + 300, ya + 2)], fill=with_a(C_RED, 200), width=2)
        brackets(dst, px - 8, py - 8, pw + 16, ph + 16, C_RED, 70, 20)

    # glitch shake near the end
    if 4.3 < t < 4.75:
        k = int(t * 30) % 3
        if k == 1:
            flash_overlay(dst, 0.10, C_RED)


def scene2(dst, t, dur):
    """Reveal: the mod itself."""
    logo_path = ASSETS / "textures" / "gui" / "logo.png"
    cx, cy = 960, 292
    p = ramp(t, 0.0, 0.45)
    # expanding rings
    for i, delay in enumerate((0.05, 0.35, 0.65)):
        rp = ramp(t, delay, delay + 1.5)
        if rp <= 0:
            continue
        r = 90 + 520 * ease_out(rp)
        a = (1 - rp) ** 2 * 0.55
        layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r),
                                      outline=with_a(C_LINE, int(a * 255)), width=2)
        dst.alpha_composite(layer)

    glow(dst, cx, cy, 300, C_LINE, 0.25 * p, 2.2)
    logo = icon_cached(logo_path, 176, Image.NEAREST)
    s = 0.75 + 0.25 * ease_out_back(ramp(t, 0.0, 0.7))
    ls = logo.resize((int(176 * s), int(176 * s)), Image.NEAREST)
    place(dst, ls, cx, cy, p)
    # rotating dashed ring
    rr = 132
    d = ImageDraw.Draw(dst)
    for k in range(24):
        ang = t * 0.55 + k * (2 * math.pi / 24)
        a = int((0.25 + 0.35 * (0.5 + 0.5 * math.sin(k * 1.7 + t * 2))) * 150 * p)
        x0, y0 = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
        x1, y1 = cx + math.cos(ang) * (rr + 9), cy + math.sin(ang) * (rr + 9)
        d.line([(x0, y0), (x1, y1)], fill=with_a(C_LINE, a), width=3)

    masked_reveal(dst, "GTNH 规划器", 146, "display", C_TEXT, 960, 552,
                  ramp(t, 0.30, 1.00), tracking=3, anchor="center",
                  glow_color=C_LINE, glow_a=0.35, glow_r=22)
    # amber "汉化" stamp + version
    p1 = ramp(t, 0.95, 1.35)
    sub_y = 672
    vtxt = "0.2.0-beta.3"
    cw = text_width("中文汉化版", font(34, "semi")) + 44
    total_w = text_width(vtxt, font(34, "semi"), 2) + 26 + cw
    x0 = 960 - total_w / 2
    label(dst, x0, sub_y, vtxt, 34, "semi", C_MUTED, tracking=2, alpha=p1)
    chip_x = x0 + text_width(vtxt, font(34, "semi"), 2) + 26
    dd = ImageDraw.Draw(dst)
    dd.rounded_rectangle((chip_x, sub_y - 26, chip_x + cw, sub_y + 26), radius=8,
                         fill=with_a(C_AMBER, int(225 * p1)),
                         outline=with_a(C_AMBER, int(255 * p1)), width=2)
    label(dst, chip_x + 22, sub_y, "中文汉化版", 34, "semi", (12, 12, 12), alpha=p1)

    p2 = ramp(t, 1.40, 1.90)
    label(dst, 960, 800, "MINECRAFT 1.7.10  ·  GTNH  ·  游戏内产线规划", 24, "semi", C_MUTED,
          tracking=6, alpha=p2, anchor="center")

    # particles
    rng = random.Random(11)
    for i in range(46):
        bx = rng.uniform(0, W)
        by = rng.uniform(0, H)
        sp = rng.uniform(14, 40)
        y = (by - t * sp) % H
        a = 0.10 + 0.18 * rng.random()
        d.point((bx, y), fill=with_a(C_LINE, int(a * 255 * clamp01(t / 0.6))))


def recipe_card(dst, x, y, w, h, title, items, rate, alpha=1.0, scale=1.0, hot=False):
    if alpha <= 0.01 or scale <= 0.01:
        return
    w2, h2 = int(w * scale), int(h * scale)
    x2, y2 = int(x + (w - w2) / 2), int(y + (h - h2) / 2)
    bevel_panel(dst, x2, y2, w2, h2, radius=12, fill=(16, 24, 32, 246),
                border_a=int((90 if hot else 55) * alpha))
    d = ImageDraw.Draw(dst)
    # header
    d.rounded_rectangle((x2 + 1, y2 + 1, x2 + w2 - 1, y2 + 30 * scale), radius=10,
                        fill=with_a((28, 44, 56), int(255 * alpha)))
    label(dst, x2 + 14, y2 + 15 * scale, title, int(19 * scale), "semi", C_TEXT, alpha=alpha)
    # item slots
    ic = int(34 * scale)
    gap = int(6 * scale)
    for i, idx in enumerate(items[:5]):
        sx = int(x2 + 14 + i * (ic + gap))
        sy = int(y2 + 42 * scale)
        d.rounded_rectangle((sx, sy, sx + ic, sy + ic), radius=4, fill=(10, 16, 22, 255),
                            outline=(50, 66, 78, 255), width=1)
        dst.alpha_composite(item_icon(idx, ic - 6), (sx + 3, sy + 3))
    # footer
    d.line([(x2 + 10, y2 + h2 - 34 * scale), (x2 + w2 - 10, y2 + h2 - 34 * scale)],
           fill=(40, 55, 66, int(200 * alpha)), width=1)
    label(dst, x2 + 14, y2 + h2 - 18 * scale, f"速率 {rate}", int(19 * scale), "semi",
          C_LINE, alpha=alpha)
    label(dst, x2 + w2 - 14, y2 + h2 - 18 * scale, "→ 产出", int(18 * scale), "body",
          C_MUTED, alpha=alpha, anchor="right")


def scene3(dst, t, dur):
    """How it works: drag recipes, connect, everything computes."""
    bx, by, bw, bh = 120, 200, 1180, 660
    p = ramp(t, 0.0, 0.5)
    bevel_panel(dst, bx, by, bw, bh, radius=18, fill=(10, 15, 21, 240), border_a=45)
    dot_grid(dst, bx + 2, by + 2, bw - 4, bh - 4, 30, C_LINE, 24)
    # tab strip
    d = ImageDraw.Draw(dst)
    tabs = ["总览", "输入", "输出"]
    tx = bx + 28
    for i, tb in enumerate(tabs):
        tw = text_width(tb, font(22, "semi")) + 34
        on = i == 0
        if on:
            d.rounded_rectangle((tx, by + 18, tx + tw, by + 62), radius=8,
                                fill=with_a(C_LINE, 210))
            label(dst, tx + tw / 2, by + 40, tb, 22, "semi", (8, 12, 16), alpha=p,
                  anchor="center")
        else:
            d.rounded_rectangle((tx, by + 18, tx + tw, by + 62), radius=8,
                                outline=with_a(C_LINE, 45), width=1)
            label(dst, tx + tw / 2, by + 40, tb, 22, "semi", C_MUTED, alpha=p,
                  anchor="center")
        tx += tw + 12
    label(dst, bx + bw - 28, by + 40, "实时", 20, "semi", C_GREEN, alpha=p * 0.9,
          anchor="right")
    d.ellipse((bx + bw - 28 - 52, by + 32, bx + bw - 28 - 42, by + 42),
              fill=with_a(C_GREEN, int(220 * p)))

    cards = [
        dict(x=bx + 70, y=by + 130, w=250, h=180, title="铁锭", items=[0, 3, 7], rate="1.0 /s"),
        dict(x=bx + 430, y=by + 250, w=250, h=180, title="钢板", items=[5, 9, 12], rate="0.5 /s"),
        dict(x=bx + 790, y=by + 130, w=250, h=180, title="电路板", items=[2, 14, 21], rate="0.25 /s"),
    ]
    times = [0.05, 0.75, 1.45]
    for c, t0 in zip(cards, times):
        k = ramp(t, t0, t0 + 0.45)
        if k <= 0:
            continue
        s = 0.86 + 0.14 * ease_out_back(k)
        dy = (1 - ease_out(k)) * -46
        recipe_card(dst, c["x"], c["y"] + dy, c["w"], c["h"], c["title"], c["items"],
                    c["rate"], alpha=clamp01(k * 1.6), scale=s,
                    hot=(t > 3.6 and c is cards[0]))

    # wires
    if t > 1.95:
        k = ramp(t, 1.95, 2.35)
        p0 = (cards[0]["x"] + 250, cards[0]["y"] + 90)
        p1 = (cards[1]["x"], cards[1]["y"] + 90)
        if k > 0:
            wire(dst, p0, (p0[0] + (p1[0] - p0[0]) * k, p1[1]), t, C_LINE, 0.95)
    if t > 2.55:
        k = ramp(t, 2.55, 2.95)
        p0 = (cards[1]["x"] + 250, cards[1]["y"] + 90)
        p1 = (cards[2]["x"], cards[2]["y"] + 90)
        if k > 0:
            wire(dst, p0, (p0[0] + (p1[0] - p0[0]) * k, p1[1]), t, C_LINE, 0.95)

    # summary panel
    sx, sy, sw, sh = 1350, 260, 450, 520
    k = ramp(t, 3.5, 4.05)
    if k > 0:
        ease = ease_out(k)
        bevel_panel(dst, sx + (1 - ease) * 60, sy, sw, sh, accent=C_LINE)
        px = sx + (1 - ease) * 60
        label(dst, px + 28, sy + 42, "总览", 30, "semi", C_TEXT, alpha=k)
        d = ImageDraw.Draw(dst)
        d.line([(px + 28, sy + 64), (px + sw - 28, sy + 64)], fill=(60, 80, 92, 160), width=1)
        rows = [("机器数", "12", ""), ("电力", "8,192", "EU/t"), ("耗时", "3.2", "s"),
                ("超频", "1.8", "×")]
        for i, (k2, v, u) in enumerate(rows):
            rk = ramp(t, 3.7 + i * 0.1, 4.0 + i * 0.1)
            ya = sy + 110 + i * 92
            label(dst, px + 28, ya, k2, 24, "body", C_MUTED, alpha=rk)
            num(dst, px + 28, ya + 34, v, 54, C_LINE, "display", alpha=rk)
            if u:
                label(dst, px + 28 + text_width(v, font(54, "display")) + 10, ya + 48, u,
                      24, "body", C_MUTED, alpha=rk)

    # sticky note in the empty corner
    nk = ramp(t, 4.2, 4.6)
    if nk > 0:
        nx, ny = bx + 70, by + 470
        d.rounded_rectangle((nx, ny, nx + 300, ny + 150), radius=6,
                            fill=with_a((250, 214, 120), int(235 * nk)))
        d.rectangle((nx + 150, ny, nx + 300, ny + 150), fill=with_a((238, 200, 104),
                                                                    int(235 * nk)))
        label(dst, nx + 24, ny + 34, "便签", 24, "semi", (92, 70, 20), alpha=nk)
        label(dst, nx + 24, ny + 74, "EU/t 按满载计", 22, "body", (86, 66, 22), alpha=nk)
        label(dst, nx + 24, ny + 110, "记得留余量", 22, "body", (86, 66, 22), alpha=nk)

    # caption chips
    chips(dst, 120, 900, ["拖入配方", "连成产线", "自动结算"], size=30, gap=16,
          active=(0 if t < 1.9 else (1 if t < 3.5 else 2)), alpha=0.95)


def dial(dst, cx, cy, r, value, alpha=1.0):
    d = ImageDraw.Draw(dst)
    d.arc((cx - r, cy - r, cx + r, cy + r), 140, 400, fill=(40, 56, 68, int(200 * alpha)),
          width=14)
    ang = 140 + 260 * clamp01(value)
    d.arc((cx - r, cy - r, cx + r, cy + r), 140, ang, fill=with_a(C_LINE, int(255 * alpha)),
          width=14)
    # ticks
    for i in range(21):
        a = math.radians(140 + 260 * i / 20)
        r0, r1 = r + 14, r + (26 if i % 5 == 0 else 20)
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=with_a(C_LINE, int((120 if i % 5 == 0 else 55) * alpha)), width=2)
    a = math.radians(ang)
    d.line([(cx + math.cos(a) * (r - 104), cy + math.sin(a) * (r - 104)),
            (cx + math.cos(a) * (r - 26), cy + math.sin(a) * (r - 26))],
           fill=with_a(C_LINE, int(255 * alpha)), width=4)
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=with_a(C_LINE, int(255 * alpha)))


def scene4(dst, t, dur):
    """Rate in, machine count / overclock / time out."""
    # left: drawer card with rate dial
    cx0, cy0 = 120, 250
    k = ramp(t, 0.05, 0.55)
    bevel_panel(dst, cx0, cy0, 520, 620, accent=C_LINE)
    label(dst, cx0 + 30, cy0 + 46, "抽屉卡", 28, "semi", C_MUTED, tracking=3, alpha=k)
    label(dst, cx0 + 30, cy0 + 92, "铁锭", 40, "semi", C_TEXT, alpha=k)
    label(dst, cx0 + 30, cy0 + 132, "DRAWER · 输入", 18, "semi", C_MUTED, tracking=4, alpha=k * 0.8)
    # dial
    v = ease_out(ramp(t, 0.35, 1.25))
    dial(dst, cx0 + 260, cy0 + 330, 120, v, alpha=k)
    n = num_str = f"{v * 1.0:.2f}"
    num(dst, cx0 + 260, cy0 + 330, n, 56, C_TEXT, "display", anchor="center")
    label(dst, cx0 + 260, cy0 + 384, "/ 秒", 26, "body", C_MUTED, anchor="center")
    # -/+ buttons
    d = ImageDraw.Draw(dst)
    for i, s in enumerate(("−", "+")):
        bx = cx0 + 70 + i * 300
        d.rounded_rectangle((bx, cy0 + 500, bx + 80, cy0 + 565), radius=10,
                            fill=(20, 30, 40, 230), outline=with_a(C_LINE, 90), width=1)
        label(dst, bx + 40, cy0 + 532, s, 34, "semi", C_LINE, anchor="center")
    label(dst, cx0 + 30, cy0 + 592, "速率 = 每秒消耗的输入", 20, "body", C_MUTED, alpha=0.65)

    # right: readouts
    stats = [
        ("机器数量", 12, "", 0),
        ("超频", 1.8, "×", 1),
        ("耗时", 3.2, "s", 2),
    ]
    for i, (name, target, unit, idx) in enumerate(stats):
        ry = 250 + i * 200
        rk = ramp(t, 1.05 + i * 0.3, 1.5 + i * 0.3)
        if rk <= 0:
            continue
        bevel_panel(dst, 720, ry, 1080, 160, radius=14, fill=(12, 19, 26, 230), border_a=45)
        label(dst, 760, ry + 40, name, 26, "semi", C_MUTED, tracking=3, alpha=rk)
        if unit == "":
            val = count(t, 1.05 + i * 0.3, 1.1, 0, target)
            txt = f"{val:.0f}"
            suffix = ""
        else:
            val = count(t, 1.5 + i * 0.35, 1.1, 0, target)
            txt = f"{val:.1f}" if unit == "s" else f"{val:.1f}"
            suffix = f" {unit}"
        num(dst, 760, ry + 118, txt, 84, C_LINE, "display", alpha=rk)
        if suffix:
            label(dst, 760 + text_width(txt, font(84, "display")) + 8, ry + 132, suffix,
                  34, "body", C_MUTED, alpha=rk)
        # mini bar
        d = ImageDraw.Draw(dst)
        d.rounded_rectangle((1600, ry + 60, 1760, ry + 74), radius=7, fill=(26, 38, 48, 230))
        bp = clamp01((t - (1.05 + i * 0.3)) / 1.2) if i == 0 else (0.72 if i == 1 else 0.35)
        d.rounded_rectangle((1600, ry + 60, 1600 + 160 * bp, ry + 74), radius=7,
                            fill=with_a(C_LINE, 220))

    label(dst, 120, 940, "给它一个速率", 34, "semi", C_TEXT, alpha=ramp(t, 1.0, 1.4))
    label(dst, 400, 940, "·", 34, "semi", C_MUTED, alpha=ramp(t, 1.0, 1.4))
    label(dst, 430, 940, "它给全部答案", 34, "semi", C_LINE, alpha=ramp(t, 1.9, 2.3))


def scene5(dst, t, dur):
    """Power: EU/t, amps, tier."""
    px, py, pw, ph = 130, 210, 940, 620
    bevel_panel(dst, px, py, pw, ph, radius=18, fill=(11, 17, 23, 240), border_a=45)
    label(dst, px + 30, py + 46, "电力报告", 28, "semi", C_TEXT, alpha=0.95)
    label(dst, px + pw - 30, py + 46, "POWER REPORT", 18, "semi", C_MUTED, tracking=6,
          alpha=0.6, anchor="right")
    d = ImageDraw.Draw(dst)
    d.line([(px + 30, py + 70), (px + pw - 30, py + 70)], fill=(55, 75, 88, 150), width=1)

    rows = [
        ("地热锅炉", 2048, "L/s 蒸汽"),
        ("大型热交换器", 4096, "EU/t"),
        ("极强热交换器", 8192, "EU/t"),
        ("特大终极热交换器", 16384, "EU/t"),
    ]
    maxv = 16384
    for i, (name, v, unit) in enumerate(rows):
        rk = ramp(t, 0.0 + i * 0.14, 0.35 + i * 0.14)
        if rk <= 0:
            continue
        ya = py + 112 + i * 128
        label(dst, px + 30, ya, name, 27, "semi", C_TEXT, alpha=rk)
        bw2 = int(520 * clamp01(v / maxv) * ease_out(rk))
        d.rounded_rectangle((px + 30, ya + 44, px + 550, ya + 56), radius=6,
                            fill=(24, 36, 46, 220))
        d.rounded_rectangle((px + 30, ya + 44, px + 30 + bw2, ya + 56), radius=6,
                            fill=with_a(C_LINE, 230))
        num(dst, px + pw - 30, ya + 20, f"{v:,}", 40, C_LINE, "display", alpha=rk,
            anchor="right")
        label(dst, px + pw - 30, ya + 52, unit, 20, "body", C_MUTED, alpha=rk, anchor="right")

    # right: big total
    rx = 1150
    k = ramp(t, 0.20, 0.60)
    total = count(t, 0.35, 1.5, 0, 8192)
    label(dst, rx, 300, "合计耗电", 26, "semi", C_MUTED, tracking=4, alpha=k)
    num(dst, rx, 400, f"{total:,.0f}", 132, C_TEXT, "display", alpha=k)
    label(dst, rx + text_width(f"{total:,.0f}", font(132, "display")) + 14, 452, "EU/t",
          40, "body", C_LINE, alpha=k)
    # amps / tier chips
    for i, (kk, vv) in enumerate((("电流", "4 A"), ("电压", "IV"), ("效率", "99.2%"))):
        ck = ramp(t, 0.95 + i * 0.16, 1.35 + i * 0.16)
        cy2 = 540 + i * 96
        d.rounded_rectangle((rx, cy2 - 34, rx + 520, cy2 + 34), radius=12,
                            fill=(14, 21, 28, 230), outline=with_a(C_LINE, 55), width=1)
        label(dst, rx + 26, cy2, kk, 26, "semi", C_MUTED, alpha=ck)
        label(dst, rx + 494, cy2, vv, 34, "semi", C_LINE, alpha=ck, anchor="right")

    label(dst, 130, 940, "每 tick 耗电 · 电流 · 电压等级，一次算清", 34, "semi", C_TEXT,
          alpha=ramp(t, 0.8, 1.2))


def marquee(dst, y, words, size, speed, t, color=C_LINE, alpha=0.16, direction=1):
    f = font(size, "semi")
    sep = "    ·    "
    strip_txt = sep.join(words) + sep
    strip = sprite(strip_txt, size, "semi", color, 2)
    sw = strip.width
    off = (t * speed * direction) % sw
    x = -off
    while x < W:
        place(dst, strip, x + sw / 2, y, alpha, anchor="center")
        x += sw


def scene6(dst, t, dur):
    """Localisation coverage stats."""
    words = ["总览", "输入", "输出", "实时", "排列", "公式", "速率", "供给", "超频",
             "耗时", "消耗", "机器", "内部", "配方", "折扣", "转向", "热", "功率"]
    marquee(dst, 152, words[::-1], 44, 52, t, C_AMBER, 0.10, -1)
    marquee(dst, 250, words, 60, 40, t, C_LINE, 0.13, 1)

    # headline with a cyan accent on 中文化
    f1, f2 = font(88, "display"), font(88, "display")
    s1 = text_sprite("全界面", f1, C_TEXT, 4)
    s2 = text_sprite("中文化", f2, C_LINE, 4)
    tot = s1.width + s2.width
    pk = ramp(t, 0.0, 0.5)
    if pk > 0:
        ytop = int(380 - s1.height / 2 + (1 - ease_out(pk)) * 40)
        place(dst, s1, 960 - tot / 2, ytop + s1.height / 2, pk, anchor="left")
        glow(dst, 960 + s2.width / 2 - 40, 380, 260, C_LINE, 0.10 * pk)
        place(dst, s2, 960 - tot / 2 + s1.width, ytop + s2.height / 2, pk, anchor="left")
    label(dst, 960, 470, "1,254 条界面词条 · 444 个机器名 · 4 台机器新中文名", 26, "body",
          C_MUTED, tracking=2, alpha=ramp(t, 0.5, 0.9), anchor="center")

    cards = [
        ("5,242", "个 class 解析", 5242, "{:,.0f}"),
        ("1,254", "条词条翻译", 1254, "{:,.0f}"),
        ("444", "个机器名", 444, "{:,.0f}"),
        ("9 / 9", "JSON 校验通过", 9, "{:,.0f}"),
    ]
    cw, gap = 400, 26
    total_w = cw * 4 + gap * 3
    x0 = (W - total_w) / 2
    for i, (txt, sub, target, fmt) in enumerate(cards):
        k = ramp(t, 0.35 + i * 0.18, 0.85 + i * 0.18)
        if k <= 0:
            continue
        s = 0.9 + 0.1 * ease_out_back(k)
        cx = x0 + i * (cw + gap) + cw / 2
        cy = 700
        bevel_panel(dst, cx - cw / 2 * s, cy - 90 * s, cw * s, 180 * s, radius=14,
                    fill=(12, 19, 26, 240), border_a=int(70 * k), accent=C_LINE)
        v = count(t, 0.35 + i * 0.18, 1.1, 0, target)
        shown = fmt.format(v) if target > 10 else ("9 / 9" if i == 3 else fmt.format(v))
        num(dst, cx, cy - 18, shown, 66, C_TEXT, "display", alpha=k, anchor="center")
        label(dst, cx, cy + 46, sub, 24, "body", C_MUTED, alpha=k, anchor="center")

    label(dst, 960, 880, "2,485 处字符串 · 0 处结构改名", 30, "semi", C_LINE,
          tracking=2, alpha=ramp(t, 1.6, 2.0), anchor="center")


def scene7(dst, t, dur):
    """Compatibility: same ids, same saves, Chinese on screen."""
    fade_rise(dst, "装上去就是中文", 76, "display", C_TEXT, 120, 210,
              ramp(t, 0.0, 0.32), tracking=3, base=0.6)
    label(dst, 128, 285, "内部标识一个没动，存档和规划照常读取", 28, "body", C_MUTED,
          tracking=1, alpha=ramp(t, 0.35, 0.75))

    pairs = [("OVERVIEW", "总览"), ("INPUTS", "输入"), ("OUTPUTS", "输出"),
             ("Live", "实时"), ("Arrange", "排列")]
    x_en, x_zh = 150, 900
    for i, (en, zh) in enumerate(pairs):
        y = 400 + i * 92
        k = ramp(t, 0.30 + i * 0.12, 0.70 + i * 0.12)
        if k <= 0:
            continue
        label(dst, x_en, y, en, 46, "semi", (140, 160, 175), tracking=3, alpha=k * 0.9)
        # strike through english as the Chinese lands
        sp = ramp(t, 1.25 + i * 0.12, 1.65 + i * 0.12)
        if sp > 0:
            wds = text_width(en, font(46, "semi"), 3)
            ImageDraw.Draw(dst).line([(x_en, y), (x_en + wds * ease_out(sp), y)],
                                     fill=with_a(C_RED, 190), width=3)
        zk = ramp(t, 1.45 + i * 0.12, 1.85 + i * 0.12)
        if zk > 0:
            dx = (1 - ease_out(zk)) * 30
            label(dst, x_zh + dx, y, zh, 46, "semi", C_LINE, tracking=3, alpha=zk)
            label(dst, 800, y, "→", 30, "semi", C_MUTED, alpha=zk * 0.7, anchor="center")

    # sweep line
    sx = 800 * ease_in_out(ramp(t, 1.1, 2.4))
    if 1.1 < t < 2.45:
        scan_sweep(dst, x_en + sx, 350, 470, 120, C_LINE, 0.35)

    # chips
    cy = 900
    items = ["标识 0 改名", "modid 不变", "mods 目录直接替换"]
    cx = 120
    for i, it in enumerate(items):
        k = ramp(t, 2.1 + i * 0.18, 2.5 + i * 0.18)
        f = font(30, "semi")
        w = text_width(it, f) + 44
        d = ImageDraw.Draw(dst)
        d.rounded_rectangle((cx, cy - 32, cx + w, cy + 32), radius=32,
                            fill=with_a(C_LINE, int(26 * k)),
                            outline=with_a(C_LINE, int(170 * k)), width=2)
        label(dst, cx + w / 2, cy, it, 30, "semi", C_LINE, alpha=k, anchor="center")
        cx += w + 18

    # jar -> mods
    jx, jy = 1520, 300
    k = ramp(t, 0.55, 0.95)
    if k > 0:
        bevel_panel(dst, jx - 140, jy - 60, 480, 190, radius=14, fill=(12, 19, 26, 235))
        label(dst, jx - 110, jy - 30, "mods/", 30, "semi", C_MUTED, alpha=k)
        label(dst, jx - 110, jy + 20, "gtnhplanner-...-zh_CN.jar", 22, "regular", C_LINE,
              alpha=k)
        label(dst, jx - 110, jy + 66, "原版存档 · 规划文件 · 服务器 保持一致", 20, "body",
              C_MUTED, alpha=k * 0.8)


def scene8(dst, t, dur):
    """Call to action."""
    cx = 960
    k = clamp01(0.35 + 0.9 * t)
    logo = icon_cached(ASSETS / "textures" / "gui" / "logo.png", 112, Image.NEAREST)
    glow(dst, cx, 210, 200, C_LINE, 0.22 * k, 2.2)
    place(dst, logo, cx, 210, k)

    fade_rise(dst, "GTNH 规划器", 96, "display", C_TEXT, cx, 360,
              ramp(t, 0.0, 0.40), tracking=3, anchor="center", base=0.65)
    label(dst, cx, 440, "中文汉化版 · 0.2.0-beta.3", 32, "semi", C_MUTED, tracking=3,
          alpha=ramp(t, 0.35, 0.75), anchor="center")

    # filename box
    fk = ramp(t, 0.6, 1.0)
    if fk > 0:
        fname = "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
        f = mono(30)
        tw = f.getlength(fname)
        bw = tw + 130
        bx = cx - bw / 2
        by = 500
        d = ImageDraw.Draw(dst)
        d.rounded_rectangle((bx, by, bx + bw, by + 76), radius=10, fill=(10, 16, 22, 240),
                            outline=with_a(C_LINE, int(150 * fk)), width=2)
        label(dst, bx + 30, by + 38, fname, 30, "regular", C_TEXT, alpha=fk)
        d.rounded_rectangle((bx + bw - 96, by + 16, bx + bw - 22, by + 60), radius=6,
                            fill=with_a(C_LINE, int(40 * fk)),
                            outline=with_a(C_LINE, int(150 * fk)), width=1)
        label(dst, bx + bw - 59, by + 38, "复制", 22, "semi", C_LINE, alpha=fk, anchor="center")
        # caret blink
        if int(t * 2) % 2 == 0:
            d.rectangle((bx + bw - 92, by + 24, bx + bw - 90, by + 52),
                        fill=with_a(C_LINE, int(200 * fk)))

    # steps
    steps = [("01", "下载"), ("02", "替换 mods 里的 jar"), ("03", "重启游戏")]
    y = 700
    widths = []
    for num_, txt in steps:
        widths.append(120 + text_width(txt, font(34, "semi")))
    total_w = sum(widths) + 60 * (len(steps) - 1)
    x = cx - total_w / 2
    for i, (num_, txt) in enumerate(steps):
        k2 = ramp(t, 1.1 + i * 0.28, 1.55 + i * 0.28)
        if k2 > 0:
            d.rounded_rectangle((x, y - 46, x + widths[i], y + 46), radius=46,
                                fill=(12, 19, 26, int(235 * k2)),
                                outline=with_a(C_LINE, int(120 * k2)), width=2)
            label(dst, x + 30, y, num_, 26, "semi", C_LINE, tracking=1, alpha=k2)
            label(dst, x + 92, y, txt, 34, "semi", C_TEXT, alpha=k2)
        if i < len(steps) - 1:
            ak = ramp(t, 1.3 + i * 0.28, 1.65 + i * 0.28)
            label(dst, x + widths[i] + 30, y, "→", 30, "semi", C_MUTED, alpha=ak,
                  anchor="center")
        x += widths[i] + 60

    # closing line
    ck = ramp(t, 2.8, 3.5)
    if ck > 0:
        masked_reveal(dst, "开 玩", 78, "display", C_LINE, cx, 880, ck, tracking=10,
                      anchor="center", glow_color=C_LINE, glow_a=0.45, glow_r=20)

    label(dst, cx, 972, "原作 Arodoid · Sbancuz   /   PlanNH by Sbancuz", 20, "body",
          C_MUTED, tracking=2, alpha=ramp(t, 2.0, 2.4) * 0.8, anchor="center")


SCENE_FN = {"s1": scene1, "s2": scene2, "s3": scene3, "s4": scene4,
            "s5": scene5, "s6": scene6, "s7": scene7, "s8": scene8}


# ------------------------------------------------------------------ driver
def frame_at(t: float) -> Image.Image:
    scene = None
    for s in SCENES:
        if s["start"] <= t < s["start"] + s["dur"]:
            scene = s
            break
    if scene is None:
        scene = SCENES[-1]
    lt = t - scene["start"]
    dst = new_frame()
    dst_global[0] = dst
    # scenes draw into a transparent layer so that translucent fills blend correctly
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    SCENE_FN[scene["id"]](layer, lt, scene["dur"])
    dst.alpha_composite(layer)
    hud(dst, t)

    # cut flash at the beginning of each scene
    if lt < 0.20:
        flash_overlay(dst, 0.50 * (1 - lt / 0.20) ** 2, C_WHITE)
    # fade in from black, fade out at the very end
    if t < 0.5:
        flash_overlay(dst, 0.85 * (1 - t / 0.5), (0, 0, 0))
    if t > TOTAL - 0.7:
        flash_overlay(dst, 0.9 * ((t - (TOTAL - 0.7)) / 0.7) ** 1.5, (0, 0, 0))
    return dst


def render_preview(times):
    out = Path("work/preview")
    out.mkdir(parents=True, exist_ok=True)
    for t in times:
        t0 = time.time()
        img = frame_at(t)
        p = out / f"t{int(t*1000):06d}.png"
        img.convert("RGB").save(p)
        print(f"{t:6.2f}s -> {p}  ({time.time()-t0:.2f}s)")


def render_video(out_path="work/video_raw.mp4", start=None, end=None, scale=1.0):
    n = int(round(TOTAL * FPS))
    f0 = int(round((start or 0) * FPS))
    f1 = n if end is None else int(round(end * FPS))
    w, h = int(W * scale), int(H * scale)
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    try:
        for fi in range(f0, f1):
            t = fi / FPS
            img = frame_at(t)
            if scale != 1.0:
                img = img.resize((w, h), Image.LANCZOS)
            proc.stdin.write(img.tobytes())
            if (fi - f0) % 60 == 0:
                el = time.time() - t_start
                done = fi - f0 + 1
                rate = done / max(el, 1e-6)
                eta = (f1 - fi) / max(rate, 1e-6)
                print(f"frame {fi}/{f1}  {rate:.1f} fps  eta {eta/60:.1f} min", flush=True)
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
        rc = proc.wait()
    print("ffmpeg rc", rc, "elapsed", round((time.time() - t_start) / 60, 2), "min")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", type=str, default="")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--out", type=str, default="work/video_raw.mp4")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--start", type=float, default=None)
    ap.add_argument("--end", type=float, default=None)
    args = ap.parse_args()
    if args.preview:
        render_preview([float(x) for x in args.preview.split(",")])
    if args.render:
        render_video(args.out, args.start, args.end, args.scale)
