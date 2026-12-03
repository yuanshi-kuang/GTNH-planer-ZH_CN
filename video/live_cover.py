"""Bilibili live-room covers (16:9, 1920x1080).

python video/live_cover.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import *  # noqa: F401,F403
import vtheme as T

SHOTS = sorted(Path("png").glob("*.png"))
ASSETS = Path("work/localized/assets/gtnhplanner")
OUT = Path(".")

NAME = "原石中的矿石"
SPACE = "space.bilibili.com/1545326934"


def label(dst, x, y, text, size, weight="body", color=C_TEXT, tracking=0.0,
          alpha=1.0, anchor="left"):
    place(dst, sprite(text, size, weight, color, tracking), x, y, alpha, anchor)


def glow_text(dst, x, y, text, size, weight, color, glow_color, tracking=0.0,
              alpha=1.0, radius=22, glow_a=0.45, anchor="center"):
    f = font(size, weight)
    sp = text_sprite(text, f, color, tracking)
    pad = radius * 2 + 4
    big = Image.new("RGBA", (sp.width + 2 * pad, sp.height + 2 * pad), (0, 0, 0, 0))
    big.paste(sp, (pad, pad))
    g = big.filter(ImageFilter.GaussianBlur(radius))
    ga = Image.new("RGBA", g.size, with_a(glow_color, 255))
    ga.putalpha(g.getchannel("A").point(lambda v: int(v * glow_a)))
    place(dst, ga, x, y, alpha)
    place(dst, sp, x, y, alpha, anchor)


def shot_bg(idx, zoom=1.06, focus=(0.5, 0.5), crop_top=26):
    im = Image.open(SHOTS[idx]).convert("RGB").crop((0, crop_top, 1920, 1038))
    vw = im.width / zoom
    vh = vw * H / W
    cx, cy = focus[0] * im.width, focus[1] * im.height
    x0 = min(max(cx - vw / 2, 0), im.width - vw)
    y0 = min(max(cy - vh / 2, 0), im.height - vh)
    return im.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.LANCZOS)


def bg_crop(idx, rect, crop_top=26):
    im = Image.open(SHOTS[idx]).convert("RGB").crop((0, crop_top, 1920, 1038))
    x1, y1, x2, y2 = rect
    # keep 16:9 by trimming the longer side around the centre
    cw, ch = x2 - x1, y2 - y1
    target = 16 / 9
    if cw / ch > target:
        nw = ch * target
        cx = (x1 + x2) / 2
        x1, x2 = cx - nw / 2, cx + nw / 2
    else:
        nh = cw / target
        cy = (y1 + y2) / 2
        y1, y2 = cy - nh / 2, cy + nh / 2
    return im.crop((int(x1), int(y1), int(x2), int(y2))).resize((W, H), Image.LANCZOS)


def left_gradient(img, width=1180, strength=250, power=1.15):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for x in range(W):
        a = int(strength * max(0.0, 1 - x / width) ** power)
        d.line([(x, 0), (x, H)], fill=(4, 8, 12, a))
    img.alpha_composite(g)


def bottom_gradient(img, strength=210, start=0.55):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(H):
        a = int(strength * max(0.0, (y - H * start) / (H * (1 - start))) ** 1.3)
        d.line([(0, y), (W, y)], fill=(3, 6, 10, a))
    img.alpha_composite(g)


def logo(dst, x, y, size):
    im = Image.open(ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    glow(dst, x + size / 2, y + size / 2, size * 1.35, C_LINE, 0.30, 2.0)
    place(dst, im.resize((size, size), Image.NEAREST), x, y, 1.0, anchor="left")


def live_badge(dst, x, y, text="直播中", color=(235, 72, 72), w=None):
    d = ImageDraw.Draw(dst)
    f = font(30, "semi")
    tw = text_width(text, f)
    w = w or int(tw + 106)
    h = 66
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=with_a(color, 240))
    cx = x + 34
    d.ellipse((cx - 7, y + h / 2 - 7, cx + 7, y + h / 2 + 7), fill=(255, 255, 255, 235))
    label(dst, cx + 22, y + h / 2, text, 30, "semi", (255, 255, 255), alpha=1.0)


def badge(dst, x, y, text, color=C_AMBER, fg=(14, 14, 14), size=28):
    f = font(size, "semi")
    w = int(text_width(text, f) + 44)
    h = size + 26
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=8, fill=with_a(color, 232))
    label(dst, x + w / 2, y + h / 2, text, size, "semi", fg, anchor="center")
    return w


def chip_row(dst, x, y, items, size=28, gap=14, color=C_LINE):
    f = font(size, "semi")
    h = size + 26
    d = ImageDraw.Draw(dst)
    for it in items:
        w = int(text_width(it, f) + 42)
        d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2,
                            fill=(8, 14, 20, 205), outline=with_a(color, 165), width=2)
        label(dst, x + w / 2, y + h / 2, it, size, "semi", color, anchor="center")
        x += w + gap
    return x


def variant_a() -> Image.Image:
    """Dark board + cyan: 稳重的技术流。"""
    bg = shot_bg(0, zoom=1.05, focus=(0.46, 0.42)).filter(ImageFilter.GaussianBlur(5))
    base = bg.convert("RGBA")
    base.alpha_composite(Image.new("RGBA", (W, H), (3, 6, 10, 158)))
    left_gradient(base, 1280, 250)
    bottom_gradient(base, 205, 0.60)
    img = base

    logo(img, 108, 96, 92)
    label(img, 224, 142, "GTNH PLANNER  ·  ZH_CN", 22, "semi", C_LINE, tracking=7, alpha=0.9)
    live_badge(img, W - 108 - 196, 108)

    glow_text(img, 108, 356, NAME, 132, "display", C_TEXT, C_LINE, tracking=4,
              radius=24, glow_a=0.34, anchor="left")
    label(img, 116, 470, "GTNH 产线规划  ·  中文讲解", 46, "semi", C_TEXT, tracking=4,
          alpha=0.96)
    d = ImageDraw.Draw(img)
    d.rectangle((116, 552, 116 + 520, 560), fill=with_a(C_LINE, 210))

    label(img, 116, 610, "GTNH 2.9.0  ·  Minecraft 1.7.10  ·  客户端模组", 26, "body",
          C_MUTED, tracking=2, alpha=0.9)
    chip_row(img, 116, 672, ["NEI 加卡", "自动配平", "电力报告", "投影落地"], 28)

    badge(img, 116, 848, "GTNH 规划器  ·  社区汉化版", C_AMBER, (12, 12, 12), 30)
    label(img, 116, 962, SPACE, 30, "regular", C_LINE, tracking=2, alpha=0.95)
    label(img, W - 108, 968, "BILIBILI  直播间", 24, "semi", C_MUTED, tracking=6,
          alpha=0.8, anchor="right")
    return img.convert("RGB")


def variant_b() -> Image.Image:
    """投影实机 + 琥珀色：列表里更抓眼。"""
    base = bg_crop(10, (200, 96, 1620, 896), crop_top=10).convert("RGBA")
    # cool the bright sky down a touch so white type stays readable
    base.alpha_composite(Image.new("RGBA", (W, H), (6, 14, 26, 104)))
    left_gradient(base, 1240, 246, 0.92)
    bottom_gradient(base, 195, 0.64)
    img = base

    logo(img, 104, 88, 84)
    label(img, 214, 130, "GTNH  ·  格雷科技：新视野", 24, "semi", C_AMBER, tracking=5,
          alpha=0.95)
    live_badge(img, W - 104 - 196, 96)

    glow_text(img, 104, 330, NAME, 126, "display", C_TEXT, C_LINE, tracking=3,
              radius=26, glow_a=0.22, anchor="left")
    label(img, 112, 440, "在游戏里画产线，机器和电力自己算", 44, "semi", C_TEXT,
          tracking=2, alpha=0.97)

    d = ImageDraw.Draw(img)
    d.rectangle((112, 524, 112 + 470, 532), fill=with_a(C_AMBER, 225))

    rows = [("01", "NEI 拖配方，一张卡一台机器"),
            ("02", "连线自动绕行，流量实时算"),
            ("03", "多方块投影，点一下就落地")]
    for i, (n, t) in enumerate(rows):
        y = 596 + i * 68
        label(img, 112, y, n, 26, "semi", C_AMBER, tracking=2)
        label(img, 176, y, t, 32, "body", C_TEXT, tracking=1, alpha=0.95)

    badge(img, 112, 848, "GTNH 规划器  ·  社区汉化版", (236, 168, 72), (12, 12, 12), 30)
    label(img, 112, 972, SPACE, 30, "regular", C_TEXT, tracking=2, alpha=0.92)
    label(img, W - 104, 976, "BILIBILI  直播间", 24, "semi", C_TEXT, tracking=6,
          alpha=0.75, anchor="right")
    return img.convert("RGB")


if __name__ == "__main__":
    for name, fn in (("直播封面-A-产线板.png", variant_a), ("直播封面-B-投影.png", variant_b)):
        p = OUT / name
        fn().save(p)
        print("wrote", p, p.stat().st_size // 1024, "KB")
