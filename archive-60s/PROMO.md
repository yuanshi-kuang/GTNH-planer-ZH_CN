# GTNH 规划器 · 中文汉化版 宣发片

60 秒、1920×1080、30fps、H.264 + AAC。全部画面与声音由脚本生成，素材取自 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 内部资源。

## 1. 交付物

| 文件 | 说明 |
|---|---|
| `gtnhplanner-zh_CN-promo-1080p.mp4` | 成片，60.00s，4.7 MB |
| `gtnhplanner-zh_CN-promo.srt` | 中文字幕（8 条，与旁白同步） |
| `gtnhplanner-zh_CN-cover-1920x1080.png` | B 站/YouTube 封面 |
| `gtnhplanner-zh_CN-storyboard.png` | 15 帧分镜预览（联系表） |

## 2. 分镜表

| # | 时间 | 画面 | 旁白 | 音效 |
|---|---|---|---|---|
| 1 | 0.00–6.82 | 滚动数字墙＋“还在手算产线吗？”，右侧“手动计算”计时器飞涨 | 在 GTNH 里搭产线，你还在拿计算器一格格硬算吗？ | 时钟滴答、低频脉动 |
| 2 | 6.82–13.82 | 冲击闪光 → 像素 Logo 点亮、光环扩散 → 标题“GTNH 规划器”＋琥珀色「中文汉化版」徽章 | GTNH 规划器，现在有中文汉化版了。 | 冲击音＋模组 `screen/open` |
| 3 | 13.82–21.82 | 规划板：三张配方卡依次落位、连线流光、右侧“总览”面板滑入，左下贴一张便签 | 把配方拖到棋盘上，连成产线，剩下的交给它算。 | 三次 `board/place`、`wire/item`、`ui/open` |
| 4 | 21.82–30.32 | 抽屉卡表盘旋到 1.00/s，右侧“机器数量 12 / 超频 1.8× / 耗时 3.2s”滚动计数 | 抽屉上设一个速率，机器数量、超频、耗时，立刻出结果。 | `dial/tier` 刻度声、`ui/tick` |
| 5 | 30.32–38.32 | 电力报告四行依次点亮（地热锅炉、大型热交换器、极强热交换器、特大终极热交换器），右侧合计 8,192 EU/t 滚动 | 耗电、电流、电压等级，电力也一并算清楚。 | `wire/power`、上升音 |
| 6 | 38.32–45.82 | 中文字墙双向滚动，四张统计卡弹出：5,242 class / 1,254 词条 / 444 机器名 / 9·9 JSON | 一千二百多条界面词条，四百多个机器名，全部中文化。 | `board/pin` 四次、`board/merge` |
| 7 | 45.82–52.93 | 英文界面词被扫描线逐条划掉、右侧浮出中文（OVERVIEW→总览 …），底部三枚兼容徽章 | 内部标识零改动，老规划照常打开，装上去就是中文。 | `wire/snap` 五次 |
| 8 | 52.93–60.00 | 收尾卡：Logo＋标题＋jar 文件名（带“复制”按钮）＋ 01 下载 / 02 替换 / 03 重启 →「开玩」 | 下载，替换，重启，开玩。 | 冲击音、`ui/toggle_on`、`screen/close` |

## 3. 制作方式

- **画面**：Python + Pillow 逐帧绘制（`video/vtheme.py` 提供辉光、渐变、遮罩揭示、贝塞尔连线等原语；`video/vrender.py` 是 8 个场景）。直接以 rawvideo 管道送入 ffmpeg，CRF 18 / 30fps，实测与源帧 PSNR ≈ 43 dB。
- **素材**：`assets/gtnhplanner/textures/structures/*.png`（多方块结构图，最近邻放大保持像素感）、`textures/gui/logo.png`（24×24 像素 Logo）、`textures/circuits/*.png`（配方槽图标）。
- **旁白**：微软 Edge Read-Aloud 神经音色 `zh-CN-YunxiNeural`（语速 +8%）。`video/vtts.py` 是零依赖的 stdlib WebSocket 客户端（协议与 `Sec-MS-GEC v2` 令牌逻辑对齐 edge-tts 7.3.1，仅本地一次性合成 8 句）。
- **音乐**：numpy 现场合成，A 小调 Am–F–C–G，100 BPM；pad + 琶音 + 底鼓/踩镲 + 冲击/上升音，无第三方音频，**无版权风险**。
- **音效**：直接采样模组自带 ogg（`sounds/board`、`wire`、`dial`、`ui`），与画面动作对位，听感上就是“这个模组的声音”。
- **混音**：旁白响度优先，音乐压到旁白下方约 12–15 dB，并按旁白包络做自动闪避（ducking）；整体 −20 dBFS RMS，峰值 −1 dBFS。

## 4. B 站发布物料（可直接改）

**标题**

> 「GTNH 规划器」中文汉化版：在游戏里画产线，机器和电力自动算

**备选标题**

- 给 GTNH 规划器做了全中文化：1,254 条词条 + 444 个机器名
- GTNH 产线别再手算了：可视化规划器 中文版 0.2.0-beta.3

**简介**

```
GTNH 规划器 0.2.0-beta.3 中文汉化版
在游戏里画产线：拖配方、连机器，机器数量 / 超频 / 耗时 / 电力 自动算。

· 1,254 条界面词条、444 个机器名、9 个 JSON 全部校验通过
· 内部标识（类名 / 方法名 / 配方键 / modid）零改名，老规划与存档照常打开
· 直接替换 mods 里的 jar 即可，无需服务端改动

下载：<在这里放你的链接>
汉化：<你的 ID>
原作：Arodoid / Sbancuz（PlanNH by Sbancuz）
```

**标签**：`GTNH` `我的世界` `Minecraft` `格雷科技` `GregTech` `模组汉化` `1.7.10`

**封面**：`gtnhplanner-zh_CN-cover-1920x1080.png`

## 5. 需要你确认/替换的地方

1. 简介里的下载链接和署名（视频内只署了原作者）。
2. 第 5 幕的四台机器数值（2,048 / 4,096 / 8,192 / 16,384 EU/t）是示意值，用于表现“电力报告”界面；如需严谨，可改成实测值。
3. 片中没有实机画面（本机没有 GTNH 客户端）。如果之后你有游戏内截图或录屏，可以把第 3、4 幕换成真实画面，可信度会更高。

## 6. 复现与修改

```powershell
$py = "C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"

# 1) 改旁白 → 重新合成（只重录改动的句子：先删 work/vo/sN.mp3）
& $py video\vnarration.py

# 2) 时长重排（场景时长跟着旁白长度走，总长固定 60s）
& $py video\vplan.py

# 3) 重做音乐/音效/混音
& $py video\vaudio.py

# 4) 重渲染画面（1800 帧，约 2.5 分钟）并封装
& $py video\vrender.py --render --out work\video_raw.mp4
& $py video\vdeliver.py
& $py video\vcover.py
```

常用改动位置：

| 想改什么 | 改哪里 |
|---|---|
| 旁白文案 | `video/vnarration.py` 的 `LINES` |
| 音色/语速 | `video/vnarration.py` 的 `VOICE` / `RATE`（如 `zh-CN-XiaoxiaoNeural`、`zh-CN-YunjianNeural`） |
| 字幕文字 | 自动跟随旁白，无需单独改 |
| 画面文案/排版 | `video/vrender.py` 里 `scene1`…`scene8` |
| 配色 | `video/vtheme.py` 顶部调色板 |
| 音乐 | `video/vaudio.py` 的 `CHORDS` / `BPM` / 各乐器增益 |

## 7. 已知取舍

- 画面是**动效图形**，不是实机录屏；UI 卡片、数值、箭头均为示意性重构，但图标、结构图、Logo、音效全部来自汉化版 jar 本体。
- 旁白为在线神经音色，个别专有名词（GTNH、EU/t、mods）按字母读；如需更自然，可换 `zh-CN-XiaoxiaoNeural` 再听感对比。
- 目前只做了 16:9。竖屏需要按 1080×1920 重排 8 个场景（约 1.5 倍工作量），脚本结构已按场景拆分，可以另写一套 `vrender_vertical.py`。
