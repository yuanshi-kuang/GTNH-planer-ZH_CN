import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vtheme import *  # noqa
from PIL import Image, ImageDraw

img = new_frame()

# title with glow
t = sprite("GTNH 规划器", 132, "display", C_TEXT, tracking=2)
gl = t.filter(ImageFilter.GaussianBlur(18))
gcol = Image.new("RGBA", gl.size, with_a(C_LINE, 255))
gl.putalpha(gl.getchannel("A").point(lambda v: int(v * 0.9)))
place(img, t, 140, 300, 1.0, anchor="left")
g2 = Image.new("RGBA", gl.size, (0, 0, 0, 0))
g2.alpha_composite(Image.composite(gcol, Image.new("RGBA", gl.size, (0, 0, 0, 0)), gl.getchannel("A")), (0, 0))
place(img, g2, 140, 300, 1.0, anchor="left")

sub = sprite("中文汉化版 · 0.2.0-beta.3", 40, "semi", C_MUTED, tracking=3)
place(img, sub, 146, 420, 1, anchor="left")

chips(img, 140, 500, ["拖入配方", "连线", "自动结算", "电力报告"], size=30, active=1)

panel(img, 140, 600, 560, 300, glow_a=0.10, accent_top=True)
d = ImageDraw.Draw(img)
d.text((180, 640), "总览", font=font(34, "semi"), fill=C_TEXT)
for i, (k, v) in enumerate([("机器数", "24"), ("耗时", "3.2 s"), ("EU/t", "8,192")]):
    place(img, sprite(k, 26, "body", C_MUTED), 180, 720 + i * 54, 1, anchor="left")
    place(img, sprite(v, 34, "semi", C_LINE), 420, 720 + i * 54, 1, anchor="left")

# machine icon
m = Image.open(r"work/localized/assets/gtnhplanner/textures/structures/thermal-boiler.png").convert("RGBA")
m2 = m.resize((m.width * 2, m.height * 2), Image.NEAREST)
glow(img, 1250, 400, 240, C_LINE, 0.18)
place(img, m2, 1250, 400)

# numbers counter style
place(img, sprite("1,254", 96, "display", C_LINE, tracking=1), 820, 180)
place(img, sprite("条界面词条", 30, "body", C_MUTED), 1050, 180, anchor="left")
place(img, sprite("gtnhplanner-0.2.0-beta.3-zh_CN.jar", 34, "regular", C_AMBER), 820, 260, anchor="left")
# mono via consola
place(img, text_sprite("5242 classes parsed / 2485 strings changed", mono(28), C_GREEN), 820, 940, anchor="left")

img.convert("RGB").save("work/style_test.png")
print("saved", img.size)
