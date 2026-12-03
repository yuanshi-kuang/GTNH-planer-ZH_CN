"""Renderer for the 5-minute GTNH Planner zh_CN introduction video.

python video/v5_render.py --preview 5,20,70        # stills
python video/v5_render.py --render --out work/v5_raw.mp4
"""
from __future__ import annotations

import argparse
import math
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from vtheme import *  # noqa: F401,F403
import vtheme as T
import v5_script as S

FFMPEG = r"C:\Users\Administrator\AppData\Roaming\SnapAny\tools\ffmpeg\8.0\ffmpeg.exe"
TL = S.build()
SCENES = TL["scenes"]
TOTAL = TL["total"]
BYID = {s["id"]: s for s in SCENES}
ASSETS = Path("work/localized/assets/gtnhplanner")
SHOT_FILES = sorted(S.SHOTS.glob("*.png"))

CH_TOTAL = max(s["ch"] for s in SCENES)
MIN_ZOOM = 1.075


# ------------------------------------------------------------------ helpers
def label(dst, x, y, text, size, weight="body", color=C_TEXT, tracking=0.0,
          alpha=1.0, anchor="left"):
    place(dst, sprite(text, size, weight, color, tracking), x, y, alpha, anchor)


def num(dst, x, y, text, size, color=C_TEXT, weight="display", tracking=0.0,
        alpha=1.0, anchor="left"):
    place(dst, text_sprite(text, font(size, weight), color, tracking), x, y, alpha, anchor)


def count(t, t0, dur, start, end, ease=ease_out):
    p = ramp(t, t0, t0 + dur)
    return start + (end - start) * ease(p)


def glow_text(dst, x, y, text, size, weight, color, glow_color, tracking=0.0,
              alpha=1.0, radius=18, glow_a=0.45, anchor="center"):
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


_img_cache: dict = {}


# screenshots where the game HUD sits right under the title bar need a smaller cut
CROP_TOP = {10: 10}


def shot_image(idx: int) -> Image.Image:
    if idx not in _img_cache:
        im = Image.open(SHOT_FILES[idx]).convert("RGB")
        # drop the OS window title bar captured at the top of every screenshot
        top = CROP_TOP.get(idx, 26)
        im = im.crop((0, top, im.width, im.height - 2))
        _img_cache[idx] = im
    return _img_cache[idx]


class Frame:
    """A Ken-Burns view of one screenshot plus the coordinate mapping."""

    def __init__(self, idx, zoom, focus, ease=ease_in_out):
        self.img = shot_image(idx)
        self.z0, self.z1 = zoom
        self.f0, self.f1 = focus
        self.ease = ease

    def crop(self, p: float):
        e = self.ease(clamp01(p))
        z = max(MIN_ZOOM, lerp(self.z0, self.z1, e))
        fx = lerp(self.f0[0], self.f1[0], e)
        fy = lerp(self.f0[1], self.f1[1], e)
        vw = W / z
        vh = vw * H / W
        iw, ih = self.img.size
        cx, cy = fx * iw, fy * ih
        x0 = min(max(cx - vw / 2, 0), iw - vw)
        y0 = min(max(cy - vh / 2, 0), ih - vh)
        return x0, y0, vw, vh

    def render(self, p: float) -> tuple[Image.Image, tuple]:
        box = self.crop(p)
        x0, y0, vw, vh = box
        crop = self.img.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh)))
        return crop.resize((W, H), Image.BICUBIC), box

    def map(self, pt, box):
        x0, y0, vw, vh = box
        return ((pt[0] - x0) * W / vw, (pt[1] - y0) * H / vh)


def overlay_callout(dst, x, y, dx, dy, text, alpha, color=C_LINE, size=27):
    if alpha <= 0.01:
        return
    tx, ty = x + dx, y + dy
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line([(x, y), (tx, ty)], fill=with_a(color, int(190 * alpha)), width=1)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=with_a(color, int(230 * alpha)), width=2)
    tw = text_width(text, font(size, "semi"))
    boxw, boxh = tw + 34, size + 26
    bx = tx - boxw / 2 if dx == 0 else (tx if dx > 0 else tx - boxw)
    by = ty - boxh / 2
    d.rounded_rectangle((bx, by, bx + boxw, by + boxh), radius=8,
                        fill=(8, 16, 22, int(235 * alpha)),
                        outline=with_a(color, int(170 * alpha)), width=1)
    layer.alpha_composite(sprite(text, size, "semi", C_TEXT).convert("RGBA"),
                          (int(bx + 17), int(by + 11)))
    dst.alpha_composite(layer)


def overlay_box(dst, rect, alpha, text=None, color=C_LINE):
    if alpha <= 0.01:
        return
    x1, y1, x2, y2 = rect
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # animated draw-on
    d.rounded_rectangle((x1, y1, x2, y2), radius=8, fill=with_a(color, int(26 * alpha)),
                        outline=with_a(color, int(210 * alpha)), width=2)
    n = 26
    for (cx, cy, sx, sy) in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
        d.line([(cx, cy), (cx + sx * n, cy)], fill=with_a(color, int(255 * alpha)), width=3)
        d.line([(cx, cy), (cx, cy + sy * n)], fill=with_a(color, int(255 * alpha)), width=3)
    dst.alpha_composite(layer)
    if text:
        f = font(26, "semi")
        tw = text_width(text, f)
        bx, by = x1, y1 - 46
        tag = Image.new("RGBA", (int(tw + 28), 38), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag)
        td.rounded_rectangle((0, 0, tag.width - 1, 37), radius=6,
                             fill=(8, 16, 22, int(238 * alpha)),
                             outline=with_a(color, int(190 * alpha)), width=1)
        tag.alpha_composite(sprite(text, 26, "semi", color), (14, 5))
        dst.alpha_composite(tag, (int(bx), int(by)))


def draw_chapter_hud(dst, sc, lt):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # corner scrim so the HUD reads over any screenshot
    scrim = Image.new("RGBA", (640, 190), (0, 0, 0, 0))
    gd = ImageDraw.Draw(scrim)
    for i in range(scrim.height):
        a = int(205 * (1 - i / scrim.height) ** 1.35)
        gd.line([(0, i), (scrim.width, i)], fill=(2, 5, 8, a))
    layer.alpha_composite(scrim, (0, 0))

    # the chapter title pops in larger on a chapter's first shot, then settles
    p = clamp01(lt / 1.6) if _is_chapter_start(sc) else 1.0
    size = int(round(lerp(42, 24, ease_out(p))))
    tag = f'{sc["ch"]:02d} / {CH_TOTAL:02d}'
    num(layer, 92, 62, tag, 22, C_LINE, "regular", alpha=0.92)
    label(layer, 92 + 92, 62, sc["chapter"], size, "semi", C_TEXT, tracking=2, alpha=0.88)
    d = ImageDraw.Draw(layer)
    d.line([(92, 88), (92 + 92 + text_width(sc["chapter"], font(size, "semi"), 2), 88)],
           fill=with_a(C_LINE, 60), width=1)
    dst.alpha_composite(layer)


def draw_subtitles(dst, sc, lt):
    """Bottom caption band with the sentence being spoken."""
    cur = None
    for s in sc["subs"]:
        if s["start"] - 0.12 <= lt <= s["start"] + s["dur"] + 0.35:
            cur = s
            break
    if not cur:
        return
    a = 1.0
    fade_in = clamp01((lt - cur["start"] + 0.12) / 0.18)
    fade_out = clamp01((cur["start"] + cur["dur"] + 0.35 - lt) / 0.2)
    a = min(fade_in, fade_out)
    band = Image.new("RGBA", (W, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    for i in range(band.height):
        al = int(200 * (i / band.height) ** 1.4)
        d.line([(0, i), (W, i)], fill=(4, 8, 12, al))
    dst.alpha_composite(band, (0, H - 210))
    f = font(34, "semi")
    txt = cur["text"]
    tw = text_width(txt, f, 1)
    label(dst, W / 2, H - 92, txt, 34, "semi", C_TEXT, tracking=1, alpha=a, anchor="center")
    d2 = ImageDraw.Draw(dst)
    d2.line([(W / 2 - tw / 2, H - 62), (W / 2 + tw / 2, H - 62)],
            fill=with_a(C_LINE, int(120 * a)), width=2)


def draw_progress(dst, t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = H - 3
    d.line([(0, y), (W, y)], fill=(30, 40, 48, 200), width=3)
    d.line([(0, y), (W * clamp01(t / TOTAL), y)], fill=with_a(C_LINE, 220), width=3)
    for sc in SCENES:
        if sc["start"] <= 0.01:
            continue
        x = W * sc["start"] / TOTAL
        d.line([(x, y - 6), (x, y)], fill=(90, 120, 135, 200), width=1)
    dst.alpha_composite(layer)


# ------------------------------------------------------------------ scenes
def scene_shot(dst, sc, lt):
    dur = sc["dur"]
    p = clamp01(lt / dur)
    shots = sc.get("shots")
    if shots:
        # multi-shot scene: pick the active shot, allow a 0.4s crossfade in
        idx = 0
        for i, sh in enumerate(shots):
            if lt >= sh[0] * dur:
                idx = i
        t_start = shots[idx][0] * dur
        kind = "shot2"
        img_idx = shots[idx][1]
        zoom = shots[idx][2]
        focus = shots[idx][3]
        fr = Frame(img_idx, zoom, focus)
        local = clamp01((lt - t_start) / max(0.001, dur - t_start))
        base, box = fr.render(local)
    else:
        fr = Frame(sc["img"], sc["zoom"], sc["focus"])
        base, box = fr.render(p)

    # dim + vignette for legibility
    dim = sc.get("dim", 0.18)
    if dim > 0:
        shade = Image.new("RGBA", (W, H), (3, 6, 10, int(255 * dim)))
        base = base.convert("RGBA")
        base.alpha_composite(shade)
    dst.paste(base.convert("RGB"), (0, 0))

    # big hook text
    for i, txt in enumerate(sc.get("big_text", [])):
        k = ramp(lt, 0.5 + i * 0.45, 1.1 + i * 0.45)
        if k > 0:
            f = font(96, "display")
            sp = text_sprite(txt, f, C_TEXT, 3)
            x = W / 2
            y = 380 + i * 118
            place(dst, sp, x, y + (1 - ease_out(k)) * 40, k, anchor="center")
            if i == 1:
                glow(dst, x, y, 320, C_LINE, 0.10 * k)

    # overlays
    for ov in sc.get("overlays", []):
        t0 = ov.get("t0", 1.0)
        a = ramp(lt, t0, t0 + 0.35)
        if a <= 0:
            continue
        if ov["kind"] == "box":
            x1, y1, x2, y2 = ov["rect"]
            pts = [fr.map((x1, y1), box), fr.map((x2, y2), box)]
            overlay_box(dst, (pts[0][0], pts[0][1], pts[1][0], pts[1][1]), a, ov.get("text"))
        elif ov["kind"] == "call":
            pt = fr.map((ov["x"] * fr.img.width, ov["y"] * fr.img.height), box)
            overlay_callout(dst, pt[0], pt[1], ov.get("dx", 0), ov.get("dy", 60),
                            ov["text"], a)
        elif ov["kind"] == "chips":
            items = ov["items"]
            every = ov.get("every", 0.4)
            y = ov.get("y", 0.8) * H
            n = len(items)
            sizes = [text_width(it, font(30, "semi")) + 44 for it in items]
            total = sum(sizes) + 16 * (n - 1)
            x = (W - total) / 2
            for i, it in enumerate(items):
                k = ramp(lt, ov["t0"] + i * every, ov["t0"] + i * every + 0.3)
                if k > 0:
                    d = ImageDraw.Draw(dst)
                    d.rounded_rectangle((x, y - 28, x + sizes[i], y + 28), radius=28,
                                        fill=(8, 16, 22, int(228 * k)),
                                        outline=with_a(C_LINE, int(170 * k)), width=2)
                    label(dst, x + sizes[i] / 2, y, it, 30, "semi", C_TEXT, alpha=k,
                          anchor="center")
                x += sizes[i] + 16

    # lower-third strip (repo / license)
    low = sc.get("lower")
    if low:
        k = ramp(lt, 1.0, 1.5)
        if k > 0:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            bw = max(text_width(t, font(24, "regular" if i == 0 else "semi")) for i, t in
                     enumerate(low)) + 60
            bx, by = 92, H - 348
            d.rounded_rectangle((bx, by, bx + bw + 20, by + 46 * len(low) + 24), radius=10,
                                fill=(6, 12, 18, int(215 * k)),
                                outline=with_a(C_LINE, int(90 * k)), width=1)
            for i, t in enumerate(low):
                label(layer, bx + 24, by + 34 + i * 46, t, 24,
                      "regular" if i == 0 else "semi",
                      C_TEXT if i == 0 else C_AMBER, alpha=k)
            dst.alpha_composite(layer)


def scene_title(dst, sc, lt):
    dur = sc["dur"]
    cx = W / 2
    # background rings
    for i, d0 in enumerate((0.0, 0.25, 0.5)):
        rp = ramp(lt, d0, d0 + 1.6)
        if rp <= 0:
            continue
        r = 120 + 620 * ease_out(rp)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((cx - r, 330 - r, cx + r, 330 + r),
                                      outline=with_a(C_LINE, int((1 - rp) ** 2 * 130)), width=2)
        dst.alpha_composite(layer)
    glow(dst, cx, 320, 420, C_LINE, 0.16 * ramp(lt, 0.0, 0.8))
    logo = Image.open(ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    scale = 6 + 2 * ease_out_back(ramp(lt, 0.0, 0.7))
    ls = logo.resize((int(24 * scale), int(24 * scale)), Image.NEAREST)
    place(dst, ls, cx, 320, ramp(lt, 0.0, 0.4))

    k = ramp(lt, 0.5, 1.2)
    if k > 0:
        glow_text(dst, cx, 560, "GTNH 规划器", 132, "display", C_TEXT, C_LINE,
                  tracking=4, alpha=k, radius=26, glow_a=0.35)
    k2 = ramp(lt, 0.9, 1.4)
    if k2 > 0:
        f = font(36, "semi")
        vtxt = "0.2.0-beta.3"
        cw = text_width("社区汉化", font(34, "semi")) + 44
        total = text_width(vtxt, f, 2) + 26 + cw
        x0 = cx - total / 2
        label(dst, x0, 690, vtxt, 36, "semi", C_MUTED, tracking=2, alpha=k2)
        cxx = x0 + text_width(vtxt, f, 2) + 26
        d = ImageDraw.Draw(dst)
        d.rounded_rectangle((cxx, 664, cxx + cw, 716), radius=8,
                            fill=with_a(C_AMBER, int(228 * k2)))
        label(dst, cxx + 22, 690, "社区汉化", 34, "semi", (12, 12, 12), alpha=k2)
    k3 = ramp(lt, 1.3, 1.8)
    label(dst, cx, 800, "Minecraft 1.7.10  ·  GTNH 2.9.0  ·  客户端模组", 26, "body", C_MUTED,
          tracking=6, alpha=k3, anchor="center")


def scene_stats(dst, sc, lt):
    # dark backdrop from the machine library, blurred
    base = shot_image(19).resize((W, H), Image.BILINEAR)
    base = base.filter(ImageFilter.GaussianBlur(9))
    base = base.convert("RGBA")
    base.alpha_composite(Image.new("RGBA", (W, H), (4, 8, 12, 218)))
    dst.paste(base.convert("RGB"), (0, 0))

    k = ramp(lt, 0.2, 0.9)
    label(dst, W / 2, 150, "关于这个汉化", 40, "semi", C_MUTED, tracking=10, alpha=k,
          anchor="center")
    if k > 0:
        glow_text(dst, W / 2, 250, "社区汉化，不是官方版本", 84, "display", C_TEXT, C_AMBER,
                  tracking=2, alpha=k, radius=20, glow_a=0.22)
    k1 = ramp(lt, 1.0, 1.4)
    label(dst, W / 2, 336, "由 GTNH 中文社区完成 · 原石中的矿石 整理发布", 28, "body",
          C_MUTED, tracking=2, alpha=k1, anchor="center")

    stats = [("5,242", "个 class 解析", 5242), ("1,254", "条界面词条", 1254),
             ("444", "个机器名", 444), ("9 / 9", "JSON 校验通过", 9)]
    cw, gap = 400, 24
    total = cw * 4 + gap * 3
    x0 = (W - total) / 2
    for i, (_, cap, target) in enumerate(stats):
        kk = ramp(lt, 2.4 + i * 0.25, 2.9 + i * 0.25)
        if kk <= 0:
            continue
        x = x0 + i * (cw + gap)
        y = 470
        panel(dst, x, y, cw, 190, fill=(10, 16, 23, 255), border=C_LINE, border_a=int(70 * kk),
              radius=14, width=2)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x, y, x + 6, y + 190), radius=3, fill=with_a(C_LINE, int(220 * kk)))
        dst.alpha_composite(img)
        v = count(lt, 2.4 + i * 0.25, 1.2, 0, target)
        if i == 3:
            txt = "9 / 9"
        else:
            txt = f"{v:,.0f}"
        num(dst, x + cw / 2, y + 74, txt, 62, C_TEXT, "display", alpha=kk, anchor="center")
        label(dst, x + cw / 2, y + 142, cap, 24, "body", C_MUTED, alpha=kk, anchor="center")

    lines = [
        ("只改显示，不动内部标识", 5.6, 716),
        ("类名 / 方法名 / 配方键 / modid 全部保持原样", 6.6, 764),
        ("老规划、老存档、服务器，照常能用", 7.6, 812),
    ]
    for txt, t0, y in lines:
        kk = ramp(lt, t0, t0 + 0.5)
        if kk > 0:
            label(dst, W / 2, y, txt, 30, "semi",
                  C_TEXT if t0 == 5.6 else C_MUTED, tracking=1, alpha=kk, anchor="center")
    kk = ramp(lt, 9.0, 9.5)
    if kk > 0:
        label(dst, W / 2, 856, "技术日志、资源 ID、调试字符串保留英文 —— 这是有意为之", 22,
              "body", C_MUTED, tracking=1, alpha=kk * 0.8, anchor="center")


def scene_steps(dst, sc, lt):
    cx = W / 2
    k = ramp(lt, 0.15, 0.7)
    label(dst, cx, 190, "安装", 40, "semi", C_MUTED, tracking=12, alpha=k, anchor="center")
    if k > 0:
        glow_text(dst, cx, 290, "三步装好", 88, "display", C_TEXT, C_LINE, tracking=3,
                  alpha=k, radius=20, glow_a=0.25)
    k1 = ramp(lt, 0.6, 1.1)
    label(dst, cx, 380, "Minecraft 1.7.10 · GTNH 2.9.0 · 客户端模组", 26, "body", C_MUTED,
          tracking=3, alpha=k1, anchor="center")

    steps = [("01", "装依赖", "NEI · ModularUI2 · GTNHLib · Mixin"),
             ("02", "放 jar", "gtnhplanner-0.2.0-beta.3-zh_CN.jar → mods"),
             ("03", "重启游戏", "客户端模组，服务器不用装；进游戏后 NEI 左侧多一个规划按钮")]
    for i, (n, title, sub) in enumerate(steps):
        kk = ramp(lt, 1.4 + i * 0.55, 1.85 + i * 0.55)
        if kk <= 0:
            continue
        y = 500 + i * 150
        x = cx - 700
        d = ImageDraw.Draw(dst)
        d.rounded_rectangle((x, y - 56, x + 1400, y + 56), radius=14,
                            fill=(10, 16, 23, int(238 * kk)),
                            outline=with_a(C_LINE, int(90 * kk)), width=2)
        d.rounded_rectangle((x + 28, y - 28, x + 100, y + 28), radius=8,
                            fill=with_a(C_LINE, int(40 * kk)),
                            outline=with_a(C_LINE, int(170 * kk)), width=1)
        label(dst, x + 64, y, n, 26, "semi", C_LINE, alpha=kk, anchor="center")
        label(dst, x + 130, y - 16, title, 34, "semi", C_TEXT, alpha=kk)
        label(dst, x + 130, y + 24, sub, 23, "body", C_MUTED, alpha=kk)


def scene_outro(dst, sc, lt):
    cx = W / 2
    glow(dst, cx, 198, 330, C_LINE, 0.16 * ramp(lt, 0.0, 0.7))
    logo = Image.open(ASSETS / "textures" / "gui" / "logo.png").convert("RGBA")
    place(dst, logo.resize((148, 148), Image.NEAREST), cx, 198, ramp(lt, 0.0, 0.45))

    k = ramp(lt, 0.35, 1.0)
    if k > 0:
        glow_text(dst, cx, 356, "原石中的矿石", 88, "display", C_TEXT, C_LINE, tracking=6,
                  alpha=k, radius=22, glow_a=0.3)
    k1 = ramp(lt, 0.8, 1.3)
    label(dst, cx, 436, "space.bilibili.com/1545326934", 28, "regular", C_LINE, tracking=2,
          alpha=k1, anchor="center")
    k2 = ramp(lt, 1.4, 1.9)
    if k2 > 0:
        d = ImageDraw.Draw(dst)
        w = text_width("请支持 GTNH 中文社区", font(36, "semi")) + 66
        d.rounded_rectangle((cx - w / 2, 500, cx + w / 2, 570), radius=35,
                            fill=with_a(C_AMBER, int(225 * k2)))
        label(dst, cx, 535, "请支持 GTNH 中文社区", 36, "semi", (12, 12, 12), alpha=k2,
              anchor="center")
    k3 = ramp(lt, 2.2, 2.7)
    label(dst, cx, 648, "汉化版仓库", 21, "semi", C_MUTED, tracking=8, alpha=k3, anchor="center")
    label(dst, cx, 692, "github.com/yuanshi-kuang/GTNH-planer-ZH_CN", 31, "regular", C_LINE,
          tracking=1, alpha=k3, anchor="center")
    k4 = ramp(lt, 2.5, 3.0)
    label(dst, cx, 740, "上游：github.com/jackwrichards/gtnh-planner-mod", 21, "body",
          C_MUTED, tracking=1, alpha=k4 * 0.95, anchor="center")
    label(dst, cx, 786, "MIT License  ·  源自 PlanNH（Sbancuz） ·  UI：TheYoingLad", 21,
          "body", C_MUTED, tracking=1, alpha=ramp(lt, 2.8, 3.3) * 0.85, anchor="center")


SCENE_FN = {"shot": scene_shot, "title": scene_title, "stats": scene_stats,
            "steps": scene_steps, "outro": scene_outro}


# ------------------------------------------------------------------ driver
def find_scene(t: float):
    for sc in SCENES:
        if sc["start"] <= t < sc["start"] + sc["dur"]:
            return sc
    return SCENES[-1]


def frame_at(t: float) -> Image.Image:
    sc = find_scene(t)
    lt = t - sc["start"]
    frame = new_frame()
    # scenes that draw their own background paint an opaque base first
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    SCENE_FN[sc["kind"]](layer, sc, lt)
    frame.alpha_composite(layer)

    draw_chapter_hud(frame, sc, lt)
    draw_subtitles(frame, sc, lt)
    draw_progress(frame, t)

    # chapter transitions dip to black
    if sc["start"] > 0 and lt < 0.30 and _is_chapter_start(sc):
        a = 1 - (lt / 0.30)
        flash_overlay_local(frame, 0.85 * a ** 1.6, (0, 0, 0))
    if t < 0.6:
        flash_overlay_local(frame, 0.9 * (1 - t / 0.6), (0, 0, 0))
    if t > TOTAL - 1.2:
        flash_overlay_local(frame, 0.95 * ((t - (TOTAL - 1.2)) / 1.2) ** 1.4, (0, 0, 0))
    return frame


def _is_chapter_start(sc):
    prev = [s for s in SCENES if s["start"] < sc["start"] - 0.001]
    return not prev or prev[-1]["ch"] != sc["ch"]


def flash_overlay_local(img, amount, color):
    if amount <= 0.002:
        return
    layer = Image.new("RGBA", img.size, with_a(color, int(255 * clamp01(amount))))
    img.alpha_composite(layer)


def render_preview(times):
    out = Path("work/preview5")
    out.mkdir(parents=True, exist_ok=True)
    for t in times:
        t0 = time.time()
        img = frame_at(t)
        p = out / f"t{int(t*1000):06d}.png"
        img.convert("RGB").save(p)
        print(f"{t:7.2f}s -> {p}  ({time.time()-t0:.2f}s)")


def render_video(out_path="work/v5_raw.mp4", start=None, end=None):
    n = int(round(TOTAL * FPS))
    f0 = int(round((start or 0) * FPS))
    f1 = n if end is None else int(round(end * FPS))
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    try:
        for fi in range(f0, f1):
            img = frame_at(fi / FPS)
            proc.stdin.write(img.tobytes())
            if (fi - f0) % 150 == 0:
                el = time.time() - t_start
                done = fi - f0 + 1
                rate = done / max(el, 1e-6)
                print(f"frame {fi}/{f1}  {rate:.1f} fps  eta {(f1-fi)/max(rate,1e-6)/60:.1f} min",
                      flush=True)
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
    ap.add_argument("--out", type=str, default="work/v5_raw.mp4")
    ap.add_argument("--start", type=float, default=None)
    ap.add_argument("--end", type=float, default=None)
    a = ap.parse_args()
    if a.preview:
        render_preview([float(x) for x in a.preview.split(",")])
    if a.render:
        render_video(a.out, a.start, a.end)
