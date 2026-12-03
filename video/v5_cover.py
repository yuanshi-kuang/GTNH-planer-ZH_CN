"""Thumbnail for the 5-minute introduction video."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import *  # noqa: F401,F403
import v5_render as R
import v5_script as S
from v5_render import label


def build() -> Image.Image:
    # background: the platinum plan board, pushed dark and slightly blurred on the left
    base = R.shot_image(0)
    box = R.Frame(0, (1.06, 1.06), ((0.46, 0.42), (0.46, 0.42))).crop(0.5)
    x0, y0, vw, vh = box
    crop = base.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.BICUBIC)

    img = crop.convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), (4, 8, 12, 110)))
    # left gradient
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grad)
    for x in range(W):
        a = int(250 * max(0.0, 1 - x / 1320) ** 1.15)
        d.line([(x, 0), (x, H)], fill=(4, 8, 12, a))
    img.alpha_composite(grad)
    # bottom gradient
    bot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(bot)
    for y in range(H):
        a = int(200 * max(0.0, (y - H * 0.55) / (H * 0.45)) ** 1.3)
        db.line([(0, y), (W, y)], fill=(3, 6, 10, a))
    img.alpha_composite(bot)

    logo = Image.open(R.ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    glow(img, 150, 170, 150, C_LINE, 0.30, 2.0)
    place(img, logo.resize((112, 112), Image.NEAREST), 96, 170, 1.0, anchor="left")

    R.glow_text(img, 96, 300, "GTNH 规划器", 118, "display", C_TEXT, C_LINE,
                tracking=2, radius=22, glow_a=0.3, anchor="left")
    d = ImageDraw.Draw(img)
    f = font(34, "semi")
    vtxt = "0.2.0-beta.3"
    label(img, 100, 390, vtxt, 34, "semi", C_MUTED, tracking=2)
    cw = text_width("社区汉化", f) + 44
    cx = 100 + text_width(vtxt, f, 2) + 22
    d.rounded_rectangle((cx, 366, cx + cw, 418), radius=8, fill=with_a(C_AMBER, 228))
    label(img, cx + 22, 390, "社区汉化", 34, "semi", (12, 12, 12))

    R.label(img, 100, 490, "从 NEI 配方到自动配平的产线规划器", 34, "semi", C_TEXT, tracking=1)
    R.label(img, 100, 540, "5 分钟看完：加卡 / 连线 / 算电力 / 机器库 / 社区方案", 26, "body",
            C_MUTED, tracking=1)

    # stat strip on its own panel so it stays readable over the board
    d.rounded_rectangle((92, 604, 852, 764), radius=16, fill=(6, 11, 17, 224),
                        outline=with_a(C_LINE, 70), width=1)
    stats = [("1,254", "条界面词条"), ("444", "个机器名"), ("0", "处结构改名")]
    for i, (v, cap) in enumerate(stats):
        R.num(img, 126 + i * 245, 636, v, 52, C_LINE, "display")
        R.label(img, 126 + i * 245, 696, cap, 21, "body", C_MUTED, tracking=1)

    # footer
    d.line([(96, 980), (1824, 980)], fill=(56, 110, 130, 90), width=1)
    R.label(img, 100, 1022, "原石中的矿石", 24, "semi", C_TEXT, tracking=3)
    R.label(img, 330, 1022, "·", 24, "semi", C_MUTED)
    R.label(img, 360, 1022, "space.bilibili.com/1545326934", 22, "regular", C_LINE)
    R.label(img, 1820, 1022, "Minecraft 1.7.10 · GTNH 2.9.0", 20, "body", C_MUTED,
            anchor="right")
    return img


if __name__ == "__main__":
    out = Path("gtnhplanner-zh_CN-intro-cover.png")
    build().convert("RGB").save(out)
    print("wrote", out)
