"""Live-room cover, Claude-palette edition (cream / clay / ink).

python video/live_cover_claude.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import W, H, C_TEXT, C_LINE  # noqa: F401
import vtheme as T

SHOTS = sorted(Path("png").glob("*.png"))
ASSETS = Path("work/localized/assets/gtnhplanner")

# ---- Claude / Anthropic 品牌色
CREAM = (242, 239, 230)
CREAM_D = (232, 226, 213)
INK = (28, 27, 24)
INK_SOFT = (74, 70, 63)
CLAY = (217, 119, 87)
CLAY_D = (176, 88, 62)
WHITE = (255, 255, 255)

NAME = "原石中的矿石"
SUB = "日常游玩 GTNH 2.9.0  ·  LV 开荒"
SPACE = "space.bilibili.com/1545326934"


def serif(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(r"C:\Windows\Fonts\simsun.ttc", size, index=0)


def sans(size: int, weight: str = "semi") -> ImageFont.FreeTypeFont:
    return T.font(size, weight)


def mono(size: int) -> ImageFont.FreeTypeFont:
    return T.mono(size)


_pool: dict = {}


def text(dst, x, y, s, f, color, alpha=1.0, anchor="left", tracking=0.0):
    key = (s, f.path if hasattr(f, "path") else id(f), f.size, tuple(color), tracking)
    img = _pool.get(key)
    if img is None:
        img = T.text_sprite(s, f, color + (255,) if len(color) == 3 else color, tracking)
        if len(_pool) > 400:
            _pool.clear()
        _pool[key] = img
    T.place(dst, img, x, y, alpha, anchor)


def paper(dst):
    yy, xx = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(7)
    n = rng.normal(0, 3.2, (H // 3, W // 3)).astype(np.float32)
    n = np.array(Image.fromarray(((n + 8) * 8).clip(0, 255).astype(np.uint8)).resize((W, H)))
    base = np.zeros((H, W, 3), np.float32)
    base[..., 0], base[..., 1], base[..., 2] = CREAM
    base += (n[..., None] - 128) * 0.35
    # 轻微暗角，纸面感
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1 - 0.10 * np.clip(r - 0.55, 0, 2) ** 1.5, 0, 1)
    base *= v[..., None]
    dst.paste(Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB"), (0, 0))


def sunburst(dst, cx, cy, r0, r1, n=44, color=CLAY, alpha=26, width=2, spread=1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(n):
        a = (i / n) * math.pi * 2 * spread - math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        d.line([(cx + ca * r0, cy + sa * r0), (cx + ca * r1, cy + sa * r1)],
               fill=color + (alpha,), width=width)
    dst.alpha_composite(layer)


def shot(idx, w, h, crop_top=26):
    im = Image.open(SHOTS[idx]).convert("RGB").crop((0, crop_top, 1920, 1038))
    target = w / h
    cw, ch = im.size
    if cw / ch > target:
        nw = int(ch * target)
        im = im.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / target)
        im = im.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
    return im.resize((w, h), Image.LANCZOS)


def shot_fill(idx, rect, w, h, crop_top=26):
    im = Image.open(SHOTS[idx]).convert("RGB").crop((0, crop_top, 1920, 1038))
    x1, y1, x2, y2 = rect
    im = im.crop((x1, y1, x2, y2))
    target = w / h
    cw, ch = im.size
    if cw / ch > target:
        nw = int(ch * target)
        im = im.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / target)
        im = im.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
    return im.resize((w, h), Image.LANCZOS)


def card(dst, idx, cx, cy, w, h, angle=-1.4, pad=22, caption="GTNH 2.9.0  ·  LV  ·  DAILY"):
    """White photo card with a caption strip, slightly rotated."""
    photo = shot(idx, w, h)
    cap_h = 62
    cw, chh = w + pad * 2, h + pad * 2 + cap_h
    card_img = Image.new("RGBA", (cw, chh), WHITE + (255,))
    card_img.paste(photo, (pad, pad))
    d = ImageDraw.Draw(card_img)
    d.line([(pad, h + pad + 18), (pad + w, h + pad + 18)], fill=CREAM_D + (255,), width=2)
    text(card_img, pad + 6, h + pad + 30, caption, mono(24), INK_SOFT)
    text(card_img, cw - pad - 6, h + pad + 30, "ZH_CN", mono(24), CLAY, anchor="right")

    # soft shadow
    sh = Image.new("RGBA", (cw + 160, chh + 160), (0, 0, 0, 0))
    dd = ImageDraw.Draw(sh)
    dd.rectangle((80, 90, 80 + cw, 90 + chh), fill=(90, 70, 55, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    dst.alpha_composite(sh, (int(cx - cw / 2) - 80, int(cy - chh / 2) - 80))

    card_rot = card_img.rotate(angle, expand=True, resample=Image.BICUBIC)
    dst.alpha_composite(card_rot, (int(cx - card_rot.width / 2), int(cy - card_rot.height / 2)))


def live_pill(dst, x, y, label="LIVE"):
    f = mono(30)
    tw = text_width = f.getlength(label)
    w, h = int(tw + 104), 64
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=CLAY + (255,))
    d.ellipse((x + 30, y + h / 2 - 8, x + 30 + 16, y + h / 2 + 8), fill=(255, 252, 246, 255))
    text(dst, x + 62, y + h / 2, label, f, (255, 252, 246))


def variant_c1() -> Image.Image:
    """纸感照片卡：米白底 + 陶土橙 + 右上旭日纹。"""
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    paper(img)
    sunburst(img, W - 120, -60, 260, 1250, n=54, color=CLAY, alpha=30, width=2)

    # 小徽标
    logo = Image.open(ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    T.place(img, logo.resize((72, 72), Image.NEAREST), 96, 96, 1.0, anchor="left")
    text(img, 184, 96, "原石中的矿石  /  BILIBILI LIVE", sans(26, "semi"), INK_SOFT, tracking=2)

    live_pill(img, 96, 190)

    text(img, 92, 310, NAME, serif(136), INK)
    text(img, 96, 486, SUB, sans(46, "semi"), INK_SOFT, tracking=1)
    d = ImageDraw.Draw(img)
    d.rectangle((96, 566, 96 + 430, 570), fill=CLAY + (255,))

    rows = [("主机", "GTNH 2.9.0"), ("进度", "LV 阶段"), ("内容", "日常开荒 · 产线折腾")]
    for i, (k, v) in enumerate(rows):
        y = 626 + i * 62
        text(img, 96, y, k, sans(27, "semi"), CLAY_D)
        text(img, 190, y, v, sans(30, "body"), INK_SOFT)

    text(img, 96, 980, SPACE, mono(30), INK_SOFT)
    text(img, W - 96, 984, "GTNH 2.9.0  ·  MC 1.7.10", mono(24), CLAY, anchor="right")

    card(img, 0, 1440, 520, 900, 506, angle=-1.6)
    return img.convert("RGB")


def variant_c2() -> Image.Image:
    """杂志跨页：左侧米白文字区，右侧实机满版，中间陶土橙竖线。"""
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    paper(img)
    sunburst(img, 210, -120, 240, 1000, n=44, color=CLAY, alpha=26, width=2)

    split = 1010
    # 右侧实机
    right = shot_fill(10, (200, 96, 1620, 896), W - split, H, crop_top=10).convert("RGBA")
    right.alpha_composite(Image.new("RGBA", (W - split, H), (250, 240, 228, 26)))
    img.alpha_composite(right, (split, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((split - 6, 0, split, H), fill=CLAY + (255,))

    # 左侧留白上的细节
    logo = Image.open(ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    T.place(img, logo.resize((64, 64), Image.NEAREST), 96, 92, 1.0, anchor="left")
    text(img, 176, 92, "BILIBILI  ·  GTNH 日常", sans(26, "semi"), INK_SOFT, tracking=3)

    text(img, 92, 250, NAME, serif(120), INK)
    text(img, 96, 408, "日常游玩", sans(52, "semi"), CLAY_D, tracking=4)
    text(img, 96, 478, "GTNH 2.9.0  ·  LV 开荒", sans(44, "semi"), INK_SOFT, tracking=1)

    d.rectangle((96, 572, 96 + 320, 576), fill=CLAY + (255,))
    text(img, 96, 616, "从 LV 起步，边玩边折腾产线", sans(30, "body"), INK_SOFT, tracking=1)
    text(img, 96, 664, "规划器 / NEI / 多方块，一起慢慢啃", sans(30, "body"), INK_SOFT, tracking=1)

    live_pill(img, 96, 760)
    text(img, 96, 986, SPACE, mono(28), INK_SOFT)

    text(img, 96 + 200, 760 + 30, "MC 1.7.10", mono(26), INK_SOFT)
    return img.convert("RGB")


if __name__ == "__main__":
    for name, fn in (("直播封面-C-纸感.png", variant_c1), ("直播封面-D-杂志.png", variant_c2)):
        p = Path(name)
        fn().save(p)
        print("wrote", p, p.stat().st_size // 1024, "KB")
