"""Visual theme + drawing primitives for the GTNH Planner zh_CN promo.

Everything is drawn with Pillow in RGBA; frames are piped to ffmpeg as rgba.
"""
from __future__ import annotations

import math
import random
import functools
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FPS = 30

# ---------------------------------------------------------------- palette
BG0 = (7, 10, 14)          # deep background
BG1 = (11, 17, 24)         # background mid
C_PANEL = (14, 22, 30)
C_LINE = (56, 225, 245)    # cyan
C_LINE_DIM = (28, 104, 118)
C_TEXT = (232, 246, 250)
C_MUTED = (124, 147, 163)
C_AMBER = (255, 180, 84)
C_RED = (255, 92, 77)
C_GREEN = (108, 235, 168)
C_WHITE = (255, 255, 255)

FONT_DIR = Path(r"C:\Windows\Fonts")
NOTO = FONT_DIR / "NotoSansSC-VF.ttf"
CONSOLA = FONT_DIR / "consola.ttf"
CONSOLAB = FONT_DIR / "consolab.ttf"

_DISPLAY_W = "Black"
_SEMI_W = "Bold"
_BODY_W = "Medium"
_REG_W = "Regular"


# ---------------------------------------------------------------- easing
def clamp01(x: float) -> float:
    return 0.0 if x < 0 else (1.0 if x > 1 else x)


def ease_out(x: float) -> float:
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_out_quint(x: float) -> float:
    x = clamp01(x)
    return 1 - (1 - x) ** 5


def ease_in(x: float) -> float:
    x = clamp01(x)
    return x ** 3


def ease_in_out(x: float) -> float:
    x = clamp01(x)
    return 3 * x ** 2 - 2 * x ** 3


def ease_out_back(x: float, s: float = 1.9) -> float:
    x = clamp01(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ramp(t: float, a: float, b: float) -> float:
    """0 before a, 1 after b, eased in between."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp01((t - a) / (b - a))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def mix(c1, c2, t: float):
    t = clamp01(t)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(len(c1)))


def rgba(c, a=255):
    if len(c) == 4:
        return (c[0], c[1], c[2], int(c[3] * a / 255))
    return (c[0], c[1], c[2], int(a))


def with_a(c, a):
    return (c[0], c[1], c[2], int(max(0, min(255, a))))


# ---------------------------------------------------------------- fonts
@functools.lru_cache(maxsize=64)
def font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(NOTO), size)
    name = {"display": _DISPLAY_W, "semi": _SEMI_W, "body": _BODY_W,
            "regular": _REG_W, "black": _DISPLAY_W}.get(weight, _REG_W)
    try:
        f.set_variation_by_name(name)
    except Exception:
        pass
    return f


@functools.lru_cache(maxsize=16)
def mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    p = CONSOLAB if bold else CONSOLA
    return ImageFont.truetype(str(p), size)


def text_width(text: str, f: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    if not text:
        return 0.0
    w = f.getlength(text)
    if tracking:
        w += tracking * max(0, len(text) - 1)
    return w


# ---------------------------------------------------------------- text sprites
def text_sprite(text: str, f: ImageFont.FreeTypeFont, color, tracking: float = 0.0,
                pad: int | None = None) -> Image.Image:
    """Render a single line to a tightly cropped RGBA sprite."""
    pad = pad if pad is not None else max(4, f.size // 6)
    w = int(math.ceil(text_width(text, f, tracking))) + pad * 2
    asc, desc = f.getmetrics()
    h = asc + desc + pad * 2
    img = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = float(pad)
    if tracking:
        for ch in text:
            d.text((x, pad), ch, font=f, fill=color)
            x += f.getlength(ch) + tracking
    else:
        d.text((pad, pad), text, font=f, fill=color)
    bbox = img.getbbox()
    if bbox:
        img = img.crop((bbox[0], max(0, bbox[1] - 0), bbox[2], min(img.height, bbox[3])))
    return img


_sp_cache: dict = {}


def sprite(text, size, weight="body", color=C_TEXT, tracking=0.0):
    key = (text, size, weight, tuple(color), tracking)
    s = _sp_cache.get(key)
    if s is None:
        s = text_sprite(text, font(size, weight), color, tracking)
        if len(_sp_cache) > 900:
            _sp_cache.clear()
        _sp_cache[key] = s
    return s


def blur_sprite(img: Image.Image, radius: float) -> Image.Image:
    key = ("blur", id(img), radius)
    return img.filter(ImageFilter.GaussianBlur(radius))


def place(dst: Image.Image, src: Image.Image, cx: float, cy: float, alpha: float = 1.0,
          anchor: str = "center"):
    """Composite src onto dst with its center (or left/right) at (cx, cy)."""
    if alpha <= 0.003 or src is None:
        return
    x = cx
    y = cy
    if anchor == "center":
        x = cx - src.width / 2
        y = cy - src.height / 2
    elif anchor == "left":
        y = cy - src.height / 2
    elif anchor == "right":
        x = cx - src.width
        y = cy - src.height / 2
    elif anchor == "midleft":  # left edge, vertically centered by cap height
        y = cy - src.height / 2
    x, y = int(round(x)), int(round(y))
    if alpha >= 0.997:
        dst.alpha_composite(src, (x, y))
    else:
        a = int(alpha * 255)
        tmp = src if a >= 255 else _with_alpha(src, a)
        dst.alpha_composite(tmp, (x, y))


@functools.lru_cache(maxsize=8)
def _alpha_lut(a: int):
    return Image.new("L", (1, 1), a)


def _with_alpha(img: Image.Image, a: int) -> Image.Image:
    img = img.copy()
    alpha = img.getchannel("A").point(lambda v: v * a // 255)
    img.putalpha(alpha)
    return img


def paste_masked(dst: Image.Image, mask: Image.Image, pos, color,
                 alpha: float = 1.0, gradient=None):
    """Fill `mask` (mode L) with a solid colour or vertical gradient and composite."""
    if alpha <= 0.003:
        return
    w, h = mask.size
    if gradient is not None:
        fill = gradient.resize((w, h)) if gradient.size != (w, h) else gradient
        if alpha < 0.997:
            fill = _with_alpha(fill, int(alpha * 255))
        fill.putalpha(Image.composite(mask, Image.new("L", (w, h), 0),
                                      Image.new("L", (w, h), 255)))
        dst.alpha_composite(fill, (int(pos[0]), int(pos[1])))
    else:
        layer = Image.new("RGBA", (w, h), rgba(color, 255))
        if alpha < 0.997:
            layer = _with_alpha(layer, int(alpha * 255))
        layer.putalpha(mask if alpha >= 0.997 else
                       mask.point(lambda v: v * int(alpha * 255) // 255))
        dst.alpha_composite(layer, (int(pos[0]), int(pos[1])))


def text_mask(text: str, f: ImageFont.FreeTypeFont, tracking: float = 0.0,
              pad: int = 12):
    tf = text_sprite(text, f, (255, 255, 255, 255), tracking, pad)
    return tf.getchannel("A")


# ---------------------------------------------------------------- gradients
def vgrad(size, stops, horizontal=False) -> Image.Image:
    """stops: [(pos0..1, (r,g,b)), ...] ascending."""
    w, h = size
    n = h if not horizontal else w
    arr = np.zeros((n, 3), np.float32)
    stops = sorted(stops, key=lambda s: s[0])
    xs = np.linspace(0, 1, n)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        m = (xs >= p0) & (xs <= p1)
        if not m.any():
            continue
        t = ((xs[m] - p0) / max(1e-6, p1 - p0))[:, None]
        arr[m] = np.array(c0)[None, :] * (1 - t) + np.array(c1)[None, :] * t
    arr[xs < stops[0][0]] = stops[0][1]
    arr[xs > stops[-1][0]] = stops[-1][1]
    arr = arr.astype(np.uint8)
    if not horizontal:
        img = Image.fromarray(arr.reshape(h, 1, 3), "RGB").resize((w, h))
    else:
        img = Image.fromarray(arr.reshape(1, w, 3), "RGB").resize((w, h))
    img = img.convert("RGBA")
    img.putalpha(255)
    return img


# ---------------------------------------------------------------- glow / sprites
@functools.lru_cache(maxsize=32)
def glow_sprite(radius: int, color, power: float = 2.0, steps: int = 64) -> Image.Image:
    d = radius * 2
    y, x = np.mgrid[0:d, 0:d]
    cx = cy = radius
    r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / radius
    a = np.clip(1 - r, 0, 1) ** power
    arr = np.zeros((d, d, 4), np.uint8)
    arr[..., 0] = color[0]
    arr[..., 1] = color[1]
    arr[..., 2] = color[2]
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def glow(dst, cx, cy, radius, color, alpha=1.0, power=2.0):
    if alpha <= 0.004:
        return
    s = glow_sprite(int(radius), tuple(color[:3]), power)
    if alpha < 0.997:
        s = _with_alpha(s, int(alpha * 255))
    dst.alpha_composite(s, (int(cx - radius), int(cy - radius)))


@functools.lru_cache(maxsize=64)
def shadow_sprite(w: int, h: int, rad: int, blur: int, alpha: int = 150) -> Image.Image:
    pad = blur * 2 + 8
    img = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=rad, fill=255)
    img = img.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.putalpha(img.point(lambda v: v * alpha // 255))
    return out


def place_shadow(dst, x, y, w, h, rad=16, blur=18, alpha=140):
    s = shadow_sprite(int(w), int(h), int(rad), int(blur), int(alpha))
    pad = blur * 2 + 8
    dst.alpha_composite(s, (int(x - pad), int(y - pad)))


# ---------------------------------------------------------------- panels
def panel(dst, x, y, w, h, *, fill=(14, 22, 30, 255), border=C_LINE, border_a=60,
          radius=14, width=2, glow_a=0.0, shadow=True, accent_top=False):
    x, y, w, h = int(x), int(y), int(w), int(h)
    if shadow:
        place_shadow(dst, x, y + 6, w, h, rad=radius, blur=20, alpha=120)
    if glow_a > 0:
        glow(dst, x + w / 2, y + h / 2, max(w, h) * 0.62, C_LINE, glow_a, 2.4)
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=fill,
                        outline=with_a(border, border_a), width=width)
    if accent_top:
        d.rounded_rectangle((x, y, x + w, y + 6), radius=radius, fill=with_a(border, 180))
        d.rectangle((x, y + 4, x + w, y + 6), fill=with_a(border, 180))
    dst.alpha_composite(layer)


def hline(dst, x1, x2, y, color, a=120, width=1):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).line([(x1, y), (x2, y)], fill=with_a(color, a), width=width)
    dst.alpha_composite(layer)


def progress_bar(dst, x, y, w, h, t, color=C_LINE, bg=(30, 44, 54, 200), radius=None):
    radius = h // 2 if radius is None else radius
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=bg)
    if t > 0:
        ww = max(h, w * clamp01(t))
        d.rounded_rectangle((x, y, x + ww, y + h), radius=radius, fill=with_a(color, 235))


def chips(dst, x, y, items, *, size=30, gap=18, padx=22, pady=12, active=None,
          alpha=1.0, color=C_LINE, text_color=None):
    """Row of pill chips; returns total width."""
    cx = x
    f = font(size, "semi")
    for i, label in enumerate(items):
        tw = text_width(label, f)
        w = tw + padx * 2
        h = size + pady * 2 - 6
        on = (active is None) or (i == active)
        d = ImageDraw.Draw(dst)
        if on:
            d.rounded_rectangle((cx, y, cx + w, y + h), radius=h // 2,
                                fill=with_a(color, int(215 * alpha)),
                                outline=with_a(color, int(235 * alpha)), width=2)
            col = text_color or (7, 10, 14)
        else:
            d.rounded_rectangle((cx, y, cx + w, y + h), radius=h // 2,
                                outline=with_a(color, int(60 * alpha)), width=1)
            col = C_MUTED
        s = sprite(label, size, "semi", col)
        place(dst, s, cx + w / 2, y + h / 2, alpha)
        cx += w + gap
    return cx - x


# ---------------------------------------------------------------- background
@functools.lru_cache(maxsize=4)
def base_background() -> Image.Image:
    img = vgrad((W, H), [(0.0, (5, 8, 12)), (0.45, (9, 15, 21)), (1.0, (6, 9, 13))])
    # subtle cyan bloom top-right / bottom-left
    glow(img, W * 0.78, H * 0.18, 620, (18, 120, 150), 0.30, 2.2)
    glow(img, W * 0.15, H * 0.92, 700, (14, 90, 130), 0.22, 2.4)
    # grid
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    step = 60
    for x in range(0, W + 1, step):
        a = 16 if x % (step * 4) else 26
        gd.line([(x, 0), (x, H)], fill=(90, 190, 210, a), width=1)
    for y in range(0, H + 1, step):
        a = 16 if y % (step * 4) else 26
        gd.line([(0, y), (W, y)], fill=(90, 190, 210, a), width=1)
    img.alpha_composite(grid)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1 - 0.55 * np.clip(r - 0.35, 0, 2) ** 1.6, 0, 1)
    vimg = Image.fromarray((v * 255).astype(np.uint8), "L")
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img.alpha_composite(Image.composite(black, Image.new("RGBA", (W, H), (0, 0, 0, 0)), vimg))
    # scanlines
    scan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scan)
    for y in range(0, H, 4):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, 26))
    img.alpha_composite(scan)
    return img


def new_frame(bg_offset=(0.0, 0.0), dim=0.0) -> Image.Image:
    img = base_background().copy()
    if dim > 0:
        shade = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * clamp01(dim))))
        img.alpha_composite(shade)
    return img


# ---------------------------------------------------------------- decorations
def brackets(dst, x, y, w, h, color=C_LINE, a=120, length=26, width=2):
    d = ImageDraw.Draw(dst)
    c = with_a(color, int(a))
    for (px, py, dx, dy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        d.line([(px, py), (px + dx * length, py)], fill=c, width=width)
        d.line([(px, py), (px, py + dy * length)], fill=c, width=width)


def crosses(dst, pts, color=C_LINE, a=70, size=7, width=2):
    d = ImageDraw.Draw(dst)
    c = with_a(color, int(a))
    for (x, y) in pts:
        d.line([(x - size, y), (x + size, y)], fill=c, width=width)
        d.line([(x, y - size), (x, y + size)], fill=c, width=width)


def noise_overlay(t: float, seed: int = 0) -> Image.Image:
    rng = random.Random(seed)
    return Image.effect_noise((W // 3, H // 3), 24).resize((W, H)).convert("RGBA")


def bezier(p0, p1, p2, p3, n=64):
    pts = []
    for i in range(n + 1):
        u = i / n
        x = ((1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0]
             + 3 * (1 - u) * u ** 2 * p2[0] + u ** 3 * p3[0])
        y = ((1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1]
             + 3 * (1 - u) * u ** 2 * p2[1] + u ** 3 * p3[1])
        pts.append((x, y))
    return pts


def dashed_polyline(draw, pts, color, width=2, dash=14, gap=10, phase=0.0):
    """Draw a dashed polyline with an offset phase (pixels)."""
    acc = -phase % (dash + gap)
    on = True
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg <= 0:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        pos = 0.0
        while pos < seg:
            step = (dash if on else gap) - (acc if acc > 0 else 0)
            step = max(0.5, step)
            take = min(step, seg - pos)
            if on:
                draw.line([(x0 + ux * pos, y0 + uy * pos),
                           (x0 + ux * (pos + take), y0 + uy * (pos + take))],
                          fill=color, width=width)
            pos += take
            acc = 0.0
            on = not on


def polyline_glow(dst, pts, color=C_LINE, width=2, a=200, glow_r=10, glow_a=0.35):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(pts, fill=with_a(color, a), width=width, joint="curve")
    if glow_a > 0:
        g = layer.filter(ImageFilter.GaussianBlur(glow_r))
        g.putalpha(g.getchannel("A").point(lambda v: int(v * glow_a)))
        dst.alpha_composite(g)
    dst.alpha_composite(layer)


__all__ = [n for n in dir() if not n.startswith("_")]
