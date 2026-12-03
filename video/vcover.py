"""Cover / poster frame (1920x1080)."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import *  # noqa: F401,F403
import vrender as R
from vrender import label, bevel_panel, masked_reveal, machine_icon, icon_cached, ASSETS

MACHINES = [
    ("thermal-boiler", "地热锅炉", "Thermal Boiler"),
    ("large-heat-exchanger", "大型热交换器", "Large Heat Exchanger"),
    ("extreme-heat-exchanger", "极强热交换器", "Extreme Heat Exchanger"),
    ("whakawhiti-wera-xl", "特大终极热交换器", "Whakawhiti Wera XL"),
]


def build() -> Image.Image:
    img = new_frame()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # left: logo + title
    logo = R.icon_cached(R.ASSETS / "textures" / "gui" / "logo.png", 128, Image.NEAREST)
    glow(layer, 150, 210, 190, C_LINE, 0.35, 2.0)
    place(layer, logo, 96, 210, 1.0, anchor="left")

    R.masked_reveal(layer, "GTNH 规划器", 126, "display", C_TEXT, 96, 400, 1.0,
                    tracking=2, glow_color=C_LINE, glow_a=0.30, glow_r=20)
    label(layer, 100, 500, "0.2.0-beta.3", 34, "semi", C_MUTED, tracking=3)

    # amber chip
    f = font(34, "semi")
    cw = text_width("中文汉化版", f) + 44
    x0 = 100 + text_width("0.2.0-beta.3", f, 3) + 24
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x0, 474, x0 + cw, 526), radius=8, fill=with_a(C_AMBER, 225))
    label(layer, x0 + 22, 500, "中文汉化版", 34, "semi", (12, 12, 12))

    label(layer, 100, 590, "在游戏内规划产线：拖配方、连机器、算电力", 34, "body", C_TEXT,
          tracking=1, alpha=0.9)
    label(layer, 100, 640, "全界面中文 · 机器名中文 · 内部标识零改动", 26, "body", C_MUTED,
          tracking=1, alpha=0.85)

    # stat row
    stats = [("5,242", "个 class 解析"), ("1,254", "条界面词条"),
             ("444", "个机器名"), ("0", "处结构改名")]
    for i, (v, cap) in enumerate(stats):
        sx = 100 + i * 250
        R.num(layer, sx, 780, v, 58, C_LINE, "display")
        label(layer, sx, 836, cap, 22, "body", C_MUTED, tracking=1)

    # right: four renamed machines
    gx, gy, card = 1120, 150, 250
    for i, (slug, zh, en) in enumerate(MACHINES):
        cx = gx + (i % 2) * 300
        cy = gy + (i // 2) * 340
        bevel_panel(layer, cx, cy, card, 300, radius=14, fill=(12, 19, 26, 240),
                    border_a=55, accent=C_LINE)
        ic = R.machine_icon(slug, 190)
        glow(layer, cx + card / 2, cy + 110, 120, C_LINE, 0.10)
        place(layer, ic, cx + card / 2, cy + 110)
        label(layer, cx + card / 2, cy + 232, zh, 24, "semi", C_TEXT, anchor="center")
        label(layer, cx + card / 2, cy + 268, en, 16, "regular", C_MUTED, anchor="center",
              alpha=0.75)

    # bottom strip
    d.line([(96, 940), (1824, 940)], fill=(56, 110, 130, 90), width=1)
    label(layer, 100, 985, "MINECRAFT 1.7.10", 22, "semi", C_MUTED, tracking=5)
    label(layer, 395, 985, "·", 22, "semi", C_MUTED)
    label(layer, 425, 985, "GTNH", 22, "semi", C_MUTED, tracking=5)
    label(layer, 1820, 985, "gtnhplanner-0.2.0-beta.3-zh_CN.jar", 22, "regular", C_LINE,
          anchor="right")

    img.alpha_composite(layer)
    return img


if __name__ == "__main__":
    out = Path("work/cover.png")
    build().convert("RGB").save(out)
    print("wrote", out, out.exists())
