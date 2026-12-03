"""Cover E in two exports: 4:3 master (1440x1080) + 16:9 (1920x1080).

All key content sits inside the central 16:9 band of the 4:3 master, so a
16:9 centre-crop of the 4:3 file still reads correctly.

python video/live_cover_43.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import C_TEXT  # noqa: F401
import vtheme as T

SHOTS = sorted(Path("png").glob("ScreenShot*.png"))
REF = Path("work/ref")

CREAM = (253, 247, 238)
CREAM2 = (243, 226, 205)
INK = (24, 22, 20)
CLAY = (217, 119, 87)
CLAY_D = (176, 88, 62)
NAME = "原石中的矿石"
SPACE = "space.bilibili.com/1545326934"
H = 1080


def label(dst, x, y, s, size, weight="semi", color=C_TEXT, alpha=1.0, anchor="left",
          tracking=0.0):
    T.place(dst, T.sprite(s, size, weight, color, tracking), x, y, alpha, anchor)


def bold(dst, x, y, s, size, fill=INK, stroke=(255, 255, 255), sw=13,
         shadow=(168, 104, 70), soff=(11, 13)):
    f = T.font(size, "display")
    pad = sw * 2 + max(abs(soff[0]), abs(soff[1])) + 16
    tmp = Image.new("RGBA", (int(f.getlength(s)) + pad * 2, int(size * 1.8) + pad * 2),
                    (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((pad, pad), s, font=f, stroke_width=sw)
    tmp = tmp.crop((0, 0, bb[2] + pad, bb[3] + pad))
    d = ImageDraw.Draw(tmp)
    if shadow:
        d.text((pad + soff[0], pad + soff[1]), s, font=f, fill=shadow + (255,),
               stroke_width=sw, stroke_fill=shadow + (255,))
    d.text((pad, pad), s, font=f, fill=fill + (255,), stroke_width=sw,
           stroke_fill=stroke + (255,))
    tmp = tmp.crop(tmp.getbbox())
    T.place(dst, tmp, x, y + tmp.height / 2, 1.0, "left")


def live_pill(dst, x, y):
    f = T.mono(26)
    w, h = int(f.getlength("LIVE") + 90), 54
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(226, 58, 58, 255))
    d.ellipse((x + 24, y + h / 2 - 7, x + 24 + 14, y + h / 2 + 7), fill=(255, 250, 245, 255))
    T.place(dst, T.text_sprite("LIVE", f, (255, 250, 245, 255)), x + 50, y + h / 2, 1.0, "left")


def emote(name, height):
    im = Image.open(REF / name).convert("RGBA")
    im = im.crop(im.getbbox())
    w = int(im.width * height / im.height)
    return im.resize((w, height), Image.LANCZOS)


def build(W: int, split: int, chibi_cx: int, chibi_h=560, chibi_bottom=1015,
          text_x=72, title=140) -> Image.Image:
    img = Image.new("RGBA", (W, H), CREAM + (255,))

    # warm gradient
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grad)
    for x in range(W):
        k = min(1.0, x / (split * 1.25))
        c = tuple(int(CREAM[i] + (CREAM2[i] - CREAM[i]) * k) for i in range(3))
        d.line([(x, 0), (x, H)], fill=c + (255,))
    img.alpha_composite(grad)

    # radiating lines from behind the character
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    cx, cy = split - 60, 640
    for i in range(44):
        a = i / 44 * 2 * math.pi + 0.4
        rd.line([(cx + math.cos(a) * 300, cy + math.sin(a) * 300),
                 (cx + math.cos(a) * 1600, cy + math.sin(a) * 1600)],
                fill=CLAY + (16,), width=3)
    img.alpha_composite(rays)

    # gameplay panel (right)
    shot = Image.open(SHOTS[0]).convert("RGB").crop((0, 26, 1920, 1038))
    pw = W - split
    target = pw / H
    cw, ch = shot.size
    nw = int(ch * target)
    shot = shot.crop((cw - nw, 0, cw, ch)).resize((pw, H), Image.LANCZOS)
    img.paste(shot, (split, 0))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle((split, 0, W, H), fill=(18, 12, 10, 48))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    d.rectangle((split - 6, 0, split, H), fill=CLAY + (255,))

    # character
    ch = emote("e023.png", chibi_h)
    ex = chibi_cx - ch.width // 2
    ey = chibi_bottom - ch.height
    sh = Image.new("RGBA", (ch.width + 90, ch.height + 90), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", ch.size, (60, 32, 18, 140)), (45, 45), ch)
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    img.alpha_composite(sh, (ex - 45 + 8, ey - 45 + 24))
    img.alpha_composite(ch, (ex, ey))

    # text column (same vertical layout for both exports)
    live_pill(img, text_x, 148)
    label(img, text_x + 4, 214, NAME, 32, "semi", (52, 44, 38), 1.0)
    d = ImageDraw.Draw(img)
    d.rectangle((text_x + 4, 244, text_x + 4 + 180, 248), fill=CLAY + (255,))

    bold(img, text_x, 268, "手搓", title)
    bold(img, text_x, 480, "LV", title, CLAY_D)
    bold(img, text_x + 2, 690, "今天也在开荒", 60, (52, 44, 38), (255, 245, 232), 9, None)
    label(img, text_x + 4, 836, "日常游玩 GTNH 2.9.0  ·  边玩边折腾", 30, "semi",
          (66, 56, 48), 1.0)
    label(img, text_x + 4, 990, SPACE, 26, "regular", (96, 82, 70), 1.0)
    return img.convert("RGB")


if __name__ == "__main__":
    # 4:3 master — 1440x1080
    a = build(W=1440, split=880, chibi_cx=975, text_x=70, title=132)
    a.save("直播封面-E-4x3.png")
    print("4:3  ->", a.size, Path("直播封面-E-4x3.png").stat().st_size // 1024, "KB")

    # 16:9 export — 1920x1080, same vertical rhythm
    b = build(W=1920, split=1150, chibi_cx=1255, text_x=205, title=150)
    b.save("直播封面-E-16x9.png")
    print("16:9 ->", b.size, Path("直播封面-E-16x9.png").stat().st_size // 1024, "KB")

    # crop demo: what a 16:9 consumer sees if they just centre-crop the 4:3 file
    c = a.crop((0, 135, 1440, 945)).resize((1920, 1080), Image.LANCZOS)
    c.save("work/cover_43_cropped_169.png")
    print("crop demo", c.size)
