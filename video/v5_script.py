"""Script + timeline for the 5-minute introduction video.

SCENES   : visual definition per shot (image index from png/, ken-burns, overlays)
NARR     : narration sentences in playback order (one TTS file each)
build()  : timeline in seconds, derived from measured narration durations
"""
from __future__ import annotations

import json
from pathlib import Path

TARGET_TOTAL = 300.0
VO_LEAD = 0.70          # silence at the head of every scene
VO_GAP = 0.30           # gap between sentences of the same scene
VO_TAIL = 1.35          # silence after the last sentence
W, H = 1920, 1080
FPS = 30

SHOTS = Path("png")

# ------------------------------------------------------------------ narration
# (scene_id, sentence)
NARR = [
    ("s00", "如果你在玩 GTNH，大概有过这种夜晚：摊开一张产线图，算到一半，发现机器数量不对。"),
    ("s00", "这支视频，介绍一个能在游戏里直接把产线画出来的模组。"),

    ("s01", "GTNH 规划器，中文汉化版。"),

    ("s02", "GTNH 的配方有等级、有超频、有线圈，还要算并机、流体和电力。"),
    ("s02", "原版游戏不会告诉你这些数字，社区里的表格也早就过期了。"),

    ("s03", "GTNH 规划器是 gtnhplanner 网站的 Minecraft 端。"),
    ("s03", "一个住在 NEI 里的流程图规划器：卡片从 NEI 配方直接生成，然后自己配平。"),
    ("s03", "它在 GitHub 上开源，MIT 协议。"),

    ("s04", "用法很直接：在 NEI 里用 R 或 U 查一个物品，点旁边的加号。"),
    ("s04", "按住 Shift 点击，还能直接选规划、选机器。"),
    ("s04", "电压等级、电流、线圈、超频，模组都替你算好了。"),

    ("s05", "每张卡就是一台机器：左边输入，右边输出，右上角是电压和电流。"),
    ("s05", "鼠标停在齿轮上，会列出这张卡的公式：供给、超频、耗时、消耗、配方速率。"),
    ("s05", "数字是怎么来的，一眼就能对。"),

    ("s06", "卡片之间用线连接，物品、流体、电力各有颜色。"),
    ("s06", "线会自己绕开障碍，交叉的地方自动跳线。"),
    ("s06", "线上标的就是实际流量，改一个数，全盘跟着变。"),

    ("s07", "左边是总览：输入二十种、输出二十四种，每种资源的速率实时刷新。"),
    ("s07", "机器和功率也按等级列在下面，要改哪一个，点设定就行。"),

    ("s08", "你只需要给一个目标，比如每秒一份铂金属粉。"),
    ("s08", "整张板子的机器数量、每条线的流量，都会重新算一遍。"),
    ("s08", "反过来锁住机器数量，它也能告诉你产量。"),

    ("s09", "非配方机器有单独的库：锅炉、涡轮、引擎、反应堆，按等级分好。"),
    ("s09", "汉化版里，这些名字都是中文的，拖出来就能进产线。"),

    ("s09b", "规划算完，可以直接落到世界里：在卡片上点放置，机器会以投影的形式出现在你面前。"),
    ("s09b", "对准位置点一下，多方块就按规划摆好；方向不对可以转，右键或 Esc 取消。"),

    ("s10", "做好的规划会存在资料库里：我的规划、共享给我，还有社区的一千多个公开方案。"),
    ("s10", "登录 gtnhplanner 的账号，还能把规划发到公共库，网页和游戏里都能看到。"),

    ("s11", "遇到问题，可以在游戏里直接发反馈。"),
    ("s11", "它会带着你的规划和日志，变成 GitHub 上的公开 issue。"),

    ("s12", "需要说明的是：这个中文版是社区汉化，不是官方版本。"),
    ("s12", "我们翻译了一千二百五十四条界面词条、四百四十四个机器名和九个数据文件。"),
    ("s12", "原则只有一条：只改显示，不动内部标识。"),
    ("s12", "类名、方法名、配方键、modid 都保持原样，所以老规划和存档照常能用。"),

    ("s13", "安装只需要三步：装好依赖，把 jar 放进 mods，重启游戏。"),
    ("s13", "客户端模组，服务器不用装。"),

    ("s14", "如果它帮你省下几个晚上，欢迎支持 GTNH 中文社区。"),
    ("s14", "我是原石中的矿石，B 站同名，仓库地址在简介里。"),
]

# ------------------------------------------------------------------ visuals
# kind: shot (screenshot) | title | stats | steps | outro
# zoom: (start, end) ; focus: (x, y) in 0..1 image space, (start, end)
# overlays: list of dicts
#   box  : rect in image px  -> draw-on rectangle + optional label
#   call : (x, y, text, dx, dy) -> label with leader line
SCENES = [
    dict(id="s00", ch=1, chapter="开场", min_dur=17.0, kind="shot", img=0,
         zoom=(1.06, 1.16), focus=((0.42, 0.42), (0.46, 0.44)),
         big_text=["GTNH 产线", "别再手算了"], dim=0.62,
         overlays=[]),
    dict(id="s01", ch=1, chapter="开场", min_dur=8.0, kind="title", dim=0.0,
         overlays=[]),
    dict(id="s02", ch=2, chapter="它要解决什么", min_dur=18.0, kind="shot", img=7,
         zoom=(1.22, 1.12), focus=((0.5, 0.5), (0.5, 0.5)),
         overlays=[dict(kind="chips", items=["等级", "超频", "线圈", "并机", "流体", "电力"],
                        y=0.80, t0=2.0, every=0.45)]),
    dict(id="s03", ch=2, chapter="它要解决什么", min_dur=22.0, kind="shot", img=1,
         zoom=(1.10, 1.02), focus=((0.5, 0.45), (0.5, 0.5)),
         overlays=[dict(kind="call", x=0.44, y=0.34, text="NEI 里的流程图规划器",
                        dx=0, dy=-90, t0=2.2)],
         lower=["github.com/jackwrichards/gtnh-planner-mod", "MIT License"]),
    dict(id="s04", ch=3, chapter="从 NEI 开始", min_dur=24.0, kind="shot", img=25,
         zoom=(1.05, 1.14), focus=((0.62, 0.62), (0.66, 0.66)),
         overlays=[dict(kind="box", rect=(1010, 648, 1552, 726), t0=2.5,
                        text="Shift+点击：直接进规划"),
                   dict(kind="call", x=0.64, y=0.30, text="R / U 查配方", dx=90, dy=-90, t0=1.2)]),
    dict(id="s05", ch=4, chapter="一张卡 = 一台机器", min_dur=24.0, kind="shot", img=8,
         zoom=(1.10, 1.02), focus=((0.55, 0.30), (0.55, 0.32)),
         overlays=[dict(kind="box", rect=(818, 198, 1284, 346), t0=2.2,
                        text="公式：供给 / 超频 / 耗时 / 消耗 / 配方"),
                   dict(kind="call", x=0.475, y=0.205, text="4A · EV 电压等级", dx=-190, dy=70, t0=1.0)]),
    dict(id="s06", ch=5, chapter="连线与流量", min_dur=24.0, kind="shot", img=0,
         zoom=(1.16, 1.26), focus=((0.52, 0.22), (0.55, 0.24)),
         overlays=[dict(kind="box", rect=(1020, 60, 1200, 165), t0=1.8,
                        text="线上的数字 = 实际流量"),
                   dict(kind="chips", items=["黄色 · 物品", "白色 · 电力", "青色 · 流体"], y=0.855,
                        t0=2.6, every=0.5)]),
    dict(id="s07", ch=6, chapter="总览栏", min_dur=20.0, kind="shot", img=23,
         zoom=(1.30, 1.18), focus=((0.10, 0.42), (0.10, 0.45)),
         overlays=[dict(kind="box", rect=(0, 130, 350, 520), t0=1.5,
                        text="输入 20 / 输出 24 · 实时速率"),
                   dict(kind="call", x=0.17, y=0.62, text="点「设定」改目标", dx=70, dy=-96, t0=3.6)]),
    dict(id="s08", ch=7, chapter="它自己配平", min_dur=22.0, kind="shot", img=9,
         zoom=(1.08, 1.16), focus=((0.47, 0.63), (0.47, 0.63)),
         overlays=[dict(kind="box", rect=(593, 468, 1188, 834), t0=1.6,
                        text="2.5 / 秒 → 10 / 秒：换更快的配置"),
                   dict(kind="call", x=0.42, y=0.30, text="锁机器数或锁产量，二者互推",
                        dx=-60, dy=-70, t0=4.0)]),
    dict(id="s09", ch=8, chapter="机器库", min_dur=20.0, kind="shot", img=19,
         zoom=(1.06, 1.14), focus=((0.30, 0.30), (0.33, 0.33)),
         overlays=[dict(kind="box", rect=(712, 186, 1046, 302), t0=1.6),
                   dict(kind="call", x=0.46, y=0.20, text="中文机器名 + 等级徽章",
                        dx=110, dy=-96, t0=3.2)]),
    dict(id="s09b", ch=9, chapter="落地到世界", min_dur=20.0, kind="shot", img=10,
         zoom=(1.04, 1.16), focus=((0.47, 0.33), (0.47, 0.36)),
         overlays=[dict(kind="box", rect=(700, 116, 1160, 622), t0=1.2),
                   dict(kind="call", x=0.47, y=0.40, text="多方块投影 · 跟着你走",
                        dx=-250, dy=130, t0=2.6),
                   dict(kind="chips", items=["卡片点「放置」", "对准落地", "右键取消"],
                        y=0.80, t0=4.2, every=0.5)]),
    dict(id="s10", ch=10, chapter="规划库与社区", min_dur=24.0, kind="shot", img=21,
         zoom=(1.12, 1.02), focus=((0.40, 0.18), (0.40, 0.20)),
         shots=[(0.0, 21, (1.62, 1.46), ((0.42, 0.135), (0.44, 0.145)), 0),
                (0.47, 22, (1.06, 1.14), ((0.42, 0.30), (0.45, 0.33)), 2)],
         overlays=[]),
    dict(id="s11", ch=11, chapter="反馈", min_dur=15.0, kind="shot", img=27,
         zoom=(1.06, 1.12), focus=((0.48, 0.45), (0.48, 0.47)),
         overlays=[dict(kind="box", rect=(620, 272, 1208, 712), t0=1.5,
                        text="随附规划与日志 → GitHub Issue")]),
    dict(id="s12", ch=12, chapter="关于这个汉化", min_dur=32.0, kind="stats", img=19,
         overlays=[]),
    dict(id="s13", ch=13, chapter="安装", min_dur=17.0, kind="steps", overlays=[]),
    dict(id="s14", ch=14, chapter="结尾", min_dur=16.0, kind="outro", overlays=[]),
]


def load_timing() -> dict:
    p = Path("work/vo5/timing.json")
    if not p.exists():
        raise SystemExit("run video/v5_tts.py first")
    return json.loads(p.read_text(encoding="utf-8"))


def build() -> dict:
    timing = load_timing()
    scenes = []
    t = 0.0
    for sc in SCENES:
        sents = [n for n in NARR if n[0] == sc["id"]]
        total_vo = sum(timing[f"{sc['id']}_{i}"]["dur"] for i in range(len(sents)))
        total_vo += VO_GAP * max(0, len(sents) - 1)
        dur = max(sc["min_dur"], VO_LEAD + total_vo + VO_TAIL)
        # place sentences
        items, cur = [], VO_LEAD
        for i, (_, text) in enumerate(sents):
            d = timing[f"{sc['id']}_{i}"]["dur"]
            items.append(dict(text=text, start=round(cur, 3), dur=round(d, 3)))
            cur += d + VO_GAP
        scenes.append(dict(sc, start=round(t, 3), dur=round(dur, 3),
                           need=round(VO_LEAD + total_vo + VO_TAIL, 3),
                           vo_total=round(cur - VO_LEAD - VO_GAP, 3), subs=items))
        t += dur
    # trim slack so the total hits the target without ever squeezing a scene
    # below what its narration needs (keeps subtitles in sync)
    if t > TARGET_TOTAL:
        excess = t - TARGET_TOTAL
        slacks = [max(0.0, sc["dur"] - sc["need"]) for sc in scenes]
        tot_slack = sum(slacks)
        if tot_slack > 1e-6:
            take = min(excess, tot_slack)
            for sc, sl in zip(scenes, slacks):
                sc["dur"] = round(sc["dur"] - take * sl / tot_slack, 3)
    t = 0.0
    for sc in scenes:
        sc["start"] = round(t, 3)
        t += sc["dur"]
    return {"scenes": scenes, "total": round(t, 3)}


if __name__ == "__main__":
    data = build()
    for sc in data["scenes"]:
        print(f'{sc["id"]} {sc["start"]:7.2f} +{sc["dur"]:5.2f}  ch{sc["ch"]:02d} {sc["chapter"]}'
              f'  vo {sc["vo_total"]:.1f}s')
    print("total", data["total"])
