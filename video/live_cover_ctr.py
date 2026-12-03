"""CTR-oriented live covers: big emote face + huge hook text + real gameplay.

python video/live_cover_ctr.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import W, H, C_TEXT  # noqa: F401
import vtheme as T

SHOTS = sorted(Path("png").glob("ScreenShot*.png"))
REF = Path("work/ref")
ASSETS = Path("work/localized/assets/gtnhplanner")

CREAM = (253, 247, 238)
CREAM2 = (243, 226, 205)
INK = (24, 22, 20)
CLAY = (217, 119, 87)
CLAY_D = (176, 88, 62)
GOLD = (255, 196, 92)
NAME = "原石中的矿石"
SPACE = "space.bilibili.com/1545326934"


def label(dst, x, y, s, size, weight="semi", color=C_TEXT, alpha=1.0, anchor="left",
          tracking=0.0):
    T.place(dst, T.sprite(s, size, weight, color, tracking), x, y, alpha, anchor)


def bold(dst, x, y, s, size, fill=INK, stroke=(255, 255, 255), sw=14,
         shadow=(150, 96, 66), soff=(10, 12), anchor="left"):
    """Heavy display type with a sticker stroke and a hard offset shadow."""
    f = T.font(size, "display")
    pad = sw * 2 + max(abs(soff[0]), abs(soff[1])) + 16
    tmp = Image.new("RGBA", (int(f.getlength(s)) + pad * 2, size * 2 + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((pad, pad), s, font=f, stroke_width=sw)
    tmp = tmp.crop((0, 0, bb[2] + pad, bb[3] + pad))
    d = ImageDraw.Draw(tmp)
    if shadow:
        d.text((pad + soff[0], pad + soff[1]), s, font=f, fill=shadow + (255,),
               stroke_width=sw, stroke_fill=shadow + (255,))
    d.text((pad, pad), s, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    tmp = tmp.crop(tmp.getbbox())
    # y is the top edge of the glyph block
    T.place(dst, tmp, x, y + tmp.height / 2, 1.0, "left")


def backdrop(split=1150, seed=3):
    """Warm paper on the left, real gameplay on the right."""
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    # warm gradient
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grad)
    for x in range(W):
        k = min(1.0, x / 1400)
        c = tuple(int(CREAM[i] + (CREAM2[i] - CREAM[i]) * k) for i in range(3))
        d.line([(x, 0), (x, H)], fill=c + (255,))
    img.alpha_composite(grad)

    # radiating lines
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    cx, cy = 560, 620
    for i in range(40):
        a = i / 40 * 2 * math.pi + seed
        rd.line([(cx + math.cos(a) * 330, cy + math.sin(a) * 330),
                 (cx + math.cos(a) * 1500, cy + math.sin(a) * 1500)],
                fill=CLAY + (18,), width=3)
    img.alpha_composite(rays)

    # gameplay on the right
    shot = Image.open(SHOTS[0]).convert("RGB").crop((0, 26, 1920, 1038))
    tw = W - split
    target = tw / H
    cw, ch = shot.size
    nw = int(ch * target)
    shot = shot.crop((cw - nw, 0, cw, ch)).resize((tw, H), Image.LANCZOS)
    img.paste(shot, (split, 0))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)), (0, 0))

    # darken the screenshot a touch, then the clay seam
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle((split, 0, W, H), fill=(18, 12, 10, 52))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    d.rectangle((split - 7, 0, split, H), fill=CLAY + (255,))
    return img


def emote(name, height, x, y_bottom, shadow=True):
    im = Image.open(REF / name).convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    w = int(im.width * height / im.height)
    im = im.resize((w, height), Image.LANCZOS)
    if shadow:
        sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", im.size, (60, 32, 18, 150)), (40, 40), im)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        return im, sh
    return im, None


def live_pill(dst, x, y, text="LIVE"):
    f = T.mono(28)
    w, h = int(f.getlength(text) + 98), 58
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(226, 58, 58, 255))
    d.ellipse((x + 26, y + h / 2 - 8, x + 26 + 16, y + h / 2 + 8), fill=(255, 250, 245, 255))
    T.place(dst, T.text_sprite(text, f, (255, 250, 245, 255)), x + 56, y + h / 2, 1.0,
            anchor="left")


def variant_e() -> Image.Image:
    """气鼓鼓 + 「手搓 LV」：受苦喜剧。"""
    img = backdrop(split=1150)
    im, sh = emote("e023.png", 620, 0, 0)
    ex = 1010 - im.width // 2
    ey = 1046 - im.height
    img.alpha_composite(sh, (ex - 40 + 10, ey - 40 + 26))
    img.alpha_composite(im, (ex, ey))

    live_pill(img, 92, 74)
    label(img, 92, 178, NAME, 38, "semi", (52, 44, 38), 1.0)
    d = ImageDraw.Draw(img)
    d.rectangle((92, 214, 92 + 210, 219), fill=CLAY + (255,))

    bold(img, 84, 250, "手搓", 168, INK, (255, 255, 255), 15, (168, 104, 70), (12, 14))
    bold(img, 84, 486, "LV", 168, CLAY_D, (255, 255, 255), 15, (168, 104, 70), (12, 14))
    bold(img, 84, 712, "今天也在开荒", 72, (52, 44, 38), (255, 245, 232), 10, None)

    label(img, 92, 880, "日常游玩 GTNH 2.9.0  ·  边玩边折腾", 32, "semi", (66, 56, 48), 1.0)
    label(img, 92, 990, SPACE, 30, "regular", (96, 82, 70), 1.0)
    return img.convert("RGB")


def variant_f() -> Image.Image:
    """星星眼 + 「LV 开荒」：高饱和、正能量。"""
    img = backdrop(split=1120)
    im, sh = emote("e060.png", 600, 0, 0)
    ex = 1000 - im.width // 2
    ey = 1048 - im.height
    img.alpha_composite(sh, (ex - 40 + 10, ey - 40 + 26))
    img.alpha_composite(im, (ex, ey))

    live_pill(img, 92, 74)
    label(img, 92, 178, NAME, 38, "semi", (52, 44, 38), 1.0)

    bold(img, 84, 236, "LV", 150, CLAY_D, (255, 255, 255), 14, (168, 104, 70), (11, 13))
    bold(img, 84 + 250, 236, "开荒", 150, INK, (255, 255, 255), 14, (168, 104, 70), (11, 13))
    bold(img, 84, 470, "日常游玩", 64, (52, 44, 38), (255, 245, 232), 10, None)
    bold(img, 84, 566, "GTNH 2.9.0", 64, CLAY_D, (255, 245, 232), 10, None)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((88, 712, 88 + 470, 712 + 66), radius=33, fill=GOLD + (255,))
    label(img, 88 + 235, 745, "慢慢来，不着急", 32, "semi", (58, 40, 16), 1.0, anchor="center")

    label(img, 92, 990, SPACE, 30, "regular", (96, 82, 70), 1.0)
    return img.convert("RGB")


if __name__ == "__main__":
    for name, fn in (("直播封面-E-手搓LV.png", variant_e), ("直播封面-F-LV开荒.png", variant_f)):
        p = Path(name)
        fn().save(p)
        print("wrote", p, p.stat().st_size // 1024, "KB")
