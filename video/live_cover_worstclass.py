"""Live cover for 《我带过的最差一届》 — cream/clay sticker style.

Uses the supplied game icon, in-game screenshots from ./png, and a chibi
reaction sticker from the png sticker pack.  1920x1080.

    python video/live_cover_worstclass.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "video"))
import vtheme as T
from vtheme import W, H

SHOT_DIR = ROOT / "png"
GAME_ICON = ROOT / "assets" / "cover2" / "game-icon.png"
CHIBI = ROOT / "work" / "ref" / "e106.png"
OUT = ROOT / "直播封面-G-最差一届.png"
OUT43 = ROOT / "直播封面-G-最差一届-4x3.png"
W43, H43 = 1440, 1080

CREAM = (253, 247, 238)
CREAM2 = (243, 226, 205)
INK = (25, 22, 20)
INK_SOFT = (65, 55, 47)
MUTED = (105, 88, 73)
CLAY = (199, 104, 72)
CLAY_D = (162, 78, 52)
RED = (226, 58, 58)
WHITE = (255, 255, 255)

NAME = "原石中的矿石"
SPACE = "space.bilibili.com/1545326934"

# Chosen game shots
SHOT_TOP = "ScreenShot_2026-11-15_131928_893.png"
SHOT_BOTTOM = "ScreenShot_2026-11-15_131902_644.png"


# ---------------------------------------------------------------- basics
def label(dst, x, y, s, size, weight="semi", color=INK, alpha=1.0, anchor="left",
          tracking=0.0):
    T.place(dst, T.sprite(s, size, weight, color, tracking), x, y, alpha, anchor)


def bold(dst, x, y, s, size, fill=INK, stroke=WHITE, sw=15,
         shadow=(168, 104, 70), soff=(12, 14)):
    """Heavy display type: white sticker outline + hard clay offset shadow."""
    f = T.font(size, "display")
    pad = sw * 2 + max(abs(soff[0]), abs(soff[1])) + 24
    w = int(f.getlength(s)) + pad * 2
    tmp = Image.new("RGBA", (max(1, w), size * 2 + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    if shadow:
        d.text((pad + soff[0], pad + soff[1]), s, font=f, fill=shadow + (255,),
               stroke_width=sw, stroke_fill=shadow + (255,))
    d.text((pad, pad), s, font=f, fill=fill + (255,), stroke_width=sw,
           stroke_fill=stroke + (255,))
    tmp = tmp.crop(tmp.getbbox())
    T.place(dst, tmp, x, y + tmp.height / 2, 1.0, "left")
    return tmp


def paper(img: Image.Image) -> None:
    yy, xx = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(11)
    n = rng.normal(0, 3.0, (H // 3, W // 3)).astype(np.float32)
    n = np.array(Image.fromarray(((n + 8) * 8).clip(0, 255).astype(np.uint8))
                 .resize((W, H)))
    base = np.zeros((H, W, 3), np.float32)
    base[..., 0], base[..., 1], base[..., 2] = CREAM
    # warm peach toward the right
    for x in range(0, W, 8):
        k = min(1.0, max(0.0, (x - 500) / 1400)) ** 1.3
        for i in range(3):
            base[:, x:x + 8, i] += (CREAM2[i] - CREAM[i]) * k
    base += (n[..., None] - 128) * 0.24
    r = np.sqrt(((xx - W * 0.46) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1 - 0.055 * np.clip(r - 0.62, 0, 2) ** 1.4, 0, 1)
    base *= v[..., None]
    img.paste(Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB"), (0, 0))


def sunburst(img: Image.Image) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 840, 710
    for i in range(48):
        a = i / 48 * math.pi * 2 - 0.12
        d.line([(cx + math.cos(a) * 270, cy + math.sin(a) * 270),
                (cx + math.cos(a) * 1550, cy + math.sin(a) * 1550)],
               fill=CLAY + (16,), width=3)
    img.alpha_composite(layer)


def cover_crop(path: Path, w: int, h: int, fx=0.5, fy=0.5,
               grade=True, crop_top=8) -> Image.Image:
    im = Image.open(path).convert("RGB")
    # trim the game's screenshot chrome (tiny tool icons) from the top
    im = im.crop((0, crop_top, im.width, im.height))
    target = w / h
    cw, ch = im.size
    if cw / ch > target:
        nw = int(ch * target)
        x0 = int((cw - nw) * fx)
        im = im.crop((x0, 0, x0 + nw, ch))
    else:
        nh = int(cw / target)
        y0 = int((ch - nh) * fy)
        im = im.crop((0, y0, cw, y0 + nh))
    im = im.resize((w, h), Image.LANCZOS)
    if grade:
        warm = Image.new("RGB", im.size, (255, 238, 219))
        im = Image.blend(im, warm, 0.07)
        # gentle contrast lift
        im = Image.eval(im, lambda v: max(0, min(255, int((v - 128) * 1.04 + 128))))
    return im


def shot_panel() -> Image.Image:
    """Two stacked classroom screenshots form the right-hand 'screen'."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px, pw = 1102, W - 1102
    split = 588
    top = cover_crop(SHOT_DIR / SHOT_TOP, pw, split + 4, fx=0.35, fy=0.5,
                     crop_top=28)
    bottom = cover_crop(SHOT_DIR / SHOT_BOTTOM, pw, H - split, fx=0.50, fy=0.5,
                        crop_top=10)
    img.paste(top, (px, 0))
    img.paste(bottom, (px, split))
    d = ImageDraw.Draw(img)
    d.rectangle((px, split - 5, W, split + 5), fill=CREAM + (255,))
    d.rectangle((px, split - 5, W, split - 1), fill=CLAY + (255,))
    # settle the bright classroom shots into the warm, inky palette
    top_shade = Image.new("RGBA", (pw, split), (35, 22, 15, 30))
    bot_shade = Image.new("RGBA", (pw, H - split), (35, 22, 15, 22))
    img.alpha_composite(top_shade, (px, 0))
    img.alpha_composite(bot_shade, (px, split))
    # soft darkening top/bottom for depth
    grad = Image.new("RGBA", (pw, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        a = 0
        if y < 100:
            a = int(38 * (1 - y / 100))
        elif y > H - 200:
            a = int(60 * ((y - (H - 200)) / 200) ** 1.4)
        gd.line([(0, y), (pw, y)], fill=(32, 20, 14, a))
    img.alpha_composite(grad, (px, 0))
    # clay seam
    d.rectangle((px - 8, 0, px, H), fill=CLAY + (255,))
    return img


def live_pill(dst, x, y, text="LIVE"):
    f = T.mono(30)
    tw = f.getlength(text)
    w, h = int(tw + 104), 64
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=RED + (255,))
    d.ellipse((x + 30, y + h / 2 - 8, x + 30 + 16, y + h / 2 + 8),
              fill=(255, 250, 245, 255))
    T.place(dst, T.text_sprite(text, f, (255, 250, 245, 255)), x + 64, y + h / 2,
            1.0, "left")


def chibi(dst):
    im = Image.open(CHIBI).convert("RGBA")
    im = im.crop(im.getbbox())
    th = 680
    im = im.resize((int(im.width * th / im.height), th), Image.LANCZOS)
    cx, bottom = 1012, 1058
    x = int(cx - im.width / 2)
    y = int(bottom - im.height)

    sh = Image.new("RGBA", (im.width + 120, im.height + 120), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", im.size, (81, 45, 26, 150)), (60, 60), im)
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    dst.alpha_composite(sh, (x - 60 + 10, y - 60 + 26))
    dst.alpha_composite(im, (x, y))

    # small red anger squiggle, echoing the reference cover
    d = ImageDraw.Draw(dst)
    points = [(628, 718), (602, 742), (628, 754), (606, 782), (626, 794)]
    d.line(points, fill=(196, 56, 42, 255), width=7, joint="curve")
    points2 = [(662, 752), (636, 776), (660, 788)]
    d.line(points2, fill=(196, 56, 42, 255), width=7, joint="curve")


def icon_card(dst):
    """Game icon as a slightly rotated white photo card."""
    icon = Image.open(GAME_ICON).convert("RGBA")
    pad_top, pad_x, pad_bottom = 16, 16, 16
    iw, ih = icon.size
    cw, chh = iw + pad_x * 2, ih + pad_top + pad_bottom
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw - 1, chh - 1), radius=16, fill=WHITE + (255,))
    card.paste(icon, (pad_x, pad_top))
    d.rounded_rectangle((pad_x - 2, pad_top - 2, pad_x + iw + 1, pad_top + ih + 1),
                        radius=8, outline=(236, 224, 207, 255), width=2)
    # small clay tab
    tab = (0, 0, 144, 38)
    d.rounded_rectangle(tab, radius=19, fill=CLAY + (255,))
    T.place(card, T.text_sprite("本场游戏", T.font(21, "semi"), (255, 250, 244, 255)),
            72, 19, 1.0, "center")

    # hard offset shadow + blur
    shadow = Image.new("RGBA", (cw + 140, chh + 140), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((70, 78, 70 + cw, 78 + chh), radius=16,
                         fill=(86, 51, 31, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))

    ang = -2.1
    card_rot = card.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh_rot = shadow.rotate(ang, expand=True, resample=Image.BICUBIC)
    cx, cy = 1648, 176
    dst.alpha_composite(sh_rot, (int(cx - sh_rot.width / 2),
                                 int(cy - sh_rot.height / 2)))
    dst.alpha_composite(card_rot, (int(cx - card_rot.width / 2),
                                   int(cy - card_rot.height / 2)))


def render() -> Image.Image:
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    paper(img)
    sunburst(img)
    img.alpha_composite(shot_panel())

    # typography
    live_pill(img, 92, 74)
    label(img, 92, 178, NAME, 38, "semi", (52, 44, 38))
    d = ImageDraw.Draw(img)
    d.rectangle((92, 214, 92 + 210, 219), fill=CLAY + (255,))

    bold(img, 82, 246, "最差", 170, INK, WHITE, 15, (168, 104, 70), (12, 14))
    bold(img, 82, 484, "一届", 170, CLAY_D, WHITE, 15, (168, 104, 70), (12, 14))
    bold(img, 82, 716, "这班没法带了", 70, (52, 44, 38), (255, 245, 232), 10, None)

    label(img, 92, 866, "日常游玩《我带过的最差一届》 · 边带边破防", 28, "semi", INK_SOFT)
    label(img, 92, 986, SPACE, 30, "regular", MUTED)

    chibi(img)
    icon_card(img)
    return img.convert("RGB")


# ---------------------------------------------------------------- 4:3 master
# 1440x1080: a tighter poster cut with the same paper / clay / sticker language.
# The chibi sits near the vertical seam; gameplay stays readable top and bottom.

def paper43(img: Image.Image) -> None:
    w, h = W43, H43
    yy, xx = np.mgrid[0:h, 0:w]
    rng = np.random.default_rng(13)
    n = rng.normal(0, 3.0, (h // 3, w // 3)).astype(np.float32)
    n = np.array(Image.fromarray(((n + 8) * 8).clip(0, 255).astype(np.uint8))
                 .resize((w, h)))
    base = np.zeros((h, w, 3), np.float32)
    base[..., 0], base[..., 1], base[..., 2] = CREAM
    for x in range(0, w, 8):
        k = min(1.0, max(0.0, (x - 340) / 1120)) ** 1.3
        for i in range(3):
            base[:, x:x + 8, i] += (CREAM2[i] - CREAM[i]) * k
    base += (n[..., None] - 128) * 0.24
    r = np.sqrt(((xx - w * 0.5) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    v = np.clip(1 - 0.05 * np.clip(r - 0.62, 0, 2) ** 1.4, 0, 1)
    base *= v[..., None]
    img.paste(Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB"), (0, 0))


def sunburst43(img: Image.Image) -> None:
    layer = Image.new("RGBA", (W43, H43), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 810, 690
    for i in range(44):
        a = i / 44 * math.pi * 2 - 0.10
        d.line([(cx + math.cos(a) * 260, cy + math.sin(a) * 260),
                (cx + math.cos(a) * 1300, cy + math.sin(a) * 1300)],
               fill=CLAY + (17,), width=2)
    img.alpha_composite(layer)


def shot_panel43() -> Image.Image:
    img = Image.new("RGBA", (W43, H43), (0, 0, 0, 0))
    px, pw = 850, W43 - 850
    split = 540
    top = cover_crop(SHOT_DIR / SHOT_TOP, pw, split + 4, fx=0.35, fy=0.5,
                     crop_top=28)
    bottom = cover_crop(SHOT_DIR / "ScreenShot_2026-11-15_132025_874.png",
                        pw, H43 - split, fx=0.55, fy=0.5, crop_top=10)
    img.paste(top, (px, 0))
    img.paste(bottom, (px, split))
    d = ImageDraw.Draw(img)
    d.rectangle((px, split - 4, W43, split + 5), fill=CREAM + (255,))
    d.rectangle((px, split - 4, W43, split), fill=CLAY + (255,))
    top_shade = Image.new("RGBA", (pw, split), (35, 22, 15, 28))
    bot_shade = Image.new("RGBA", (pw, H43 - split), (35, 22, 15, 22))
    img.alpha_composite(top_shade, (px, 0))
    img.alpha_composite(bot_shade, (px, split))
    grad = Image.new("RGBA", (pw, H43), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H43):
        a = 0
        if y < 90:
            a = int(36 * (1 - y / 90))
        elif y > H43 - 180:
            a = int(56 * ((y - (H43 - 180)) / 180) ** 1.4)
        gd.line([(0, y), (pw, y)], fill=(32, 20, 14, a))
    img.alpha_composite(grad, (px, 0))
    d.rectangle((px - 7, 0, px, H43), fill=CLAY + (255,))
    return img


def live_pill43(dst, x, y, text="LIVE"):
    f = T.mono(28)
    tw = f.getlength(text)
    w, h = int(tw + 96), 58
    d = ImageDraw.Draw(dst)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=RED + (255,))
    d.ellipse((x + 27, y + h / 2 - 7, x + 27 + 14, y + h / 2 + 7),
              fill=(255, 250, 245, 255))
    T.place(dst, T.text_sprite(text, f, (255, 250, 245, 255)), x + 56, y + h / 2,
            1.0, "left")


def chibi43(dst):
    im = Image.open(CHIBI).convert("RGBA")
    im = im.crop(im.getbbox())
    th = 590
    im = im.resize((int(im.width * th / im.height), th), Image.LANCZOS)
    cx, bottom = 940, 1052
    x = int(cx - im.width / 2)
    y = int(bottom - im.height)

    sh = Image.new("RGBA", (im.width + 110, im.height + 110), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", im.size, (81, 45, 26, 150)), (55, 55), im)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    dst.alpha_composite(sh, (x - 55 + 9, y - 55 + 24))
    dst.alpha_composite(im, (x, y))

    d = ImageDraw.Draw(dst)
    points = [(602, 724), (578, 746), (602, 758), (582, 784), (600, 795)]
    d.line(points, fill=(196, 56, 42, 255), width=6, joint="curve")
    points2 = [(634, 756), (610, 778), (632, 790)]
    d.line(points2, fill=(196, 56, 42, 255), width=6, joint="curve")


def icon_card43(dst):
    icon = Image.open(GAME_ICON).convert("RGBA")
    k = 0.80
    icon = icon.resize((int(icon.width * k), int(icon.height * k)), Image.LANCZOS)
    pad_top, pad_x, pad_bottom = 13, 13, 13
    iw, ih = icon.size
    cw, chh = iw + pad_x * 2, ih + pad_top + pad_bottom
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw - 1, chh - 1), radius=14, fill=WHITE + (255,))
    card.paste(icon, (pad_x, pad_top))
    d.rounded_rectangle((pad_x - 2, pad_top - 2, pad_x + iw + 1, pad_top + ih + 1),
                        radius=7, outline=(236, 224, 207, 255), width=2)
    tab = (0, 0, 118, 31)
    d.rounded_rectangle(tab, radius=15, fill=CLAY + (255,))
    T.place(card, T.text_sprite("本场游戏", T.font(17, "semi"), (255, 250, 244, 255)),
            59, 15.5, 1.0, "center")

    shadow = Image.new("RGBA", (cw + 120, chh + 120), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((60, 68, 60 + cw, 68 + chh), radius=14,
                         fill=(86, 51, 31, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))

    ang = -2.1
    card_rot = card.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh_rot = shadow.rotate(ang, expand=True, resample=Image.BICUBIC)
    cx, cy = 1235, 180
    dst.alpha_composite(sh_rot, (int(cx - sh_rot.width / 2),
                                 int(cy - sh_rot.height / 2)))
    dst.alpha_composite(card_rot, (int(cx - card_rot.width / 2),
                                   int(cy - card_rot.height / 2)))


def render_43() -> Image.Image:
    img = Image.new("RGBA", (W43, H43), CREAM + (255,))
    paper43(img)
    sunburst43(img)
    img.alpha_composite(shot_panel43())

    live_pill43(img, 62, 78)
    label(img, 62, 168, NAME, 34, "semi", (52, 44, 38))
    d = ImageDraw.Draw(img)
    d.rectangle((62, 204, 62 + 190, 209), fill=CLAY + (255,))

    bold(img, 54, 238, "最差", 136, INK, WHITE, 14, (168, 104, 70), (11, 13))
    bold(img, 54, 448, "一届", 136, CLAY_D, WHITE, 14, (168, 104, 70), (11, 13))
    bold(img, 54, 686, "这班没法带了", 58, (52, 44, 38), (255, 245, 232), 9, None)

    label(img, 62, 834, "日常游玩《我带过的最差一届》 · 边带边破防", 26, "semi", INK_SOFT)
    label(img, 62, 1000, SPACE, 26, "regular", MUTED)

    chibi43(img)
    icon_card43(img)
    return img.convert("RGB")


if __name__ == "__main__":
    im = render()
    im.save(OUT)
    print("16:9 ->", im.size, OUT.stat().st_size // 1024, "KB")

    im43 = render_43()
    im43.save(OUT43)
    print("4:3  ->", im43.size, OUT43.stat().st_size // 1024, "KB")

