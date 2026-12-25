# GTNH 规划器 · 中文汉化版

<div align="center">

![version](https://img.shields.io/badge/version-0.2.0--beta.3-3ad1e6)
![minecraft](https://img.shields.io/badge/Minecraft-1.7.10-62b47a)
![loader](https://img.shields.io/badge/Forge-1.7.10-orange)
![license](https://img.shields.io/badge/license-MIT-blue)
![lang](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-ffb454)

**非官方社区汉化版本** · 给 [GTNH Planner](https://github.com/jackwrichards/gtnh-planner-mod) 套一层完整中文界面

在游戏里画产线：从 NEI 拖配方、连线，机器数量 / 超频 / 耗时 / 电力自动配平

[下载](#下载) · [安装](#安装) · [汉化范围](#汉化范围) · [常见问题](#常见问题) · [鸣谢](#鸣谢)

</div>

![GTNH 规划器 中文版](docs/board.jpg)

---

## 这是什么

[GTNH Planner](https://github.com/jackwrichards/gtnh-planner-mod) 是 [gtnhplanner.com](https://gtnhplanner.com) 的 Minecraft 端：一个住在 NEI 里的流程图式产线规划器。卡片从 NEI 配方直接生成，整张板子会自己配平。

本仓库是它的**社区中文汉化版**：把界面、机器名、提示、公式面板、错误信息等玩家可见文本翻成简体中文，**不改动任何内部标识**，所以老规划、老存档、服务器都照常能用。

> ⚠️ **这是社区作品，不是官方版本。**
> 与上游作者无关；上游也不为本汉化提供支持。遇到问题请先在本仓库提 issue，确认是上游 bug 再提到[上游仓库](https://github.com/jackwrichards/gtnh-planner-mod/issues)。

## 功能

| 功能 | 说明 |
|---|---|
| **NEI 直接加卡** | 用 `R` / `U` 查物品，点 `+` 或规划按钮即可把配方放上画布；机器、电压等级、电流、线圈、超频自动算好 |
| **会自己配平的画布** | 给定一个产物的速率，或锁定某台机器的数量，全盘的机器数与每条线的流量都会重算 |
| **自动连线** | 物品 / 流体 / 电力分色，线会自己绕开障碍，交叉处自动跳线，线上直接标实际流量 |
| **公式可追溯** | 鼠标停在齿轮上，能看到供给、超频次数、耗时、消耗、配方速率是怎么算出来的 |
| **机器库** | 非配方机器按类型和等级分好（锅炉、涡轮、引擎、反应堆……），拖出来就能进产线 |
| **规划库与社区** | 我的规划 / 共享给我 / 社区公开方案（游戏内 1,100+ 份），支持搜索与按等级、版本筛选 |
| **网页账号互通** | 用 gtnhplanner.com 账号登录，可以把规划发到公共库，网页和游戏内都能看到 |
| **纯客户端** | 服务器不需要安装本模组 |

## 下载

| 文件 | 适用 | 说明 |
|---|---|---|
| `gtnhplanner-0.2.0-beta.3-zh_CN.jar` | Minecraft **1.7.10** · GTNH **2.9.0 – 2.9.3**（V1.2 起适配 **2.9.3**；当前为 **V1.3**） | 直接替换原版 jar，**不要**与原版同时放进 `mods` |

> ⬇️ **下载**：直接点仓库根目录的 [gtnhplanner-0.2.0-beta.3-zh_CN.jar](./gtnhplanner-0.2.0-beta.3-zh_CN.jar) → 右侧「Download raw file」保存；
> 或到 [Releases](../../releases) 页面下载同一个文件。

- 版本：`0.2.0-beta.3`（对应上游 0.2.0-beta.3）· 汉化 **V1.3**
- 大小：15,461,171 字节
- SHA-256：

```text
63EDCFAC6A480759FC59A27CFB585F62E2C08815BC5DE695CF11DCCCC3EB44EE
```

V1.3 更新内容见 [RELEASE-V1.3.md](./RELEASE-V1.3.md)，修复明细见 [V1.3-修复记录.md](./V1.3-修复记录.md)；V1.2 更新见 [RELEASE-V1.2.md](./RELEASE-V1.2.md)、[适配说明-2026-12-25.md](./适配说明-2026-12-25.md)。

下载后建议校验一下：

```powershell
# Windows PowerShell
Get-FileHash .\gtnhplanner-0.2.0-beta.3-zh_CN.jar -Algorithm SHA256
```

```bash
# macOS / Linux
sha256sum gtnhplanner-0.2.0-beta.3-zh_CN.jar
```

## 发布约定（维护者 / 接手的 Agent）

- **版本号**：上游版本保持与上游一致（当前 `0.2.0-beta.3`），本地汉化版本为 `V1.x`（当前 `V1.3`）。
- **Release 标题**：`<上游版本> · <汉化版本>`，例如 `0.2.0-beta.3 · V1.3`。
- **Tag**：`v<上游版本>-zh_CN-<汉化版本>`，例如 `v0.2.0-beta.3-zh_CN-V1.3`；推送 tag 后由 `.github/workflows/release.yml` 自动创建 Release 并上传根目录 jar。
- **发布说明**：`RELEASE-<汉化版本>.md`；同时更新本 README 的版本、大小、SHA-256 和 `V<汉化版本>-修复记录.md`。
- **产物**：仓库根目录 `gtnhplanner-<上游版本>-zh_CN.jar` 必须与 Release 附件一致。
- **分支流程**：开发提交推到 `zh-cn-next`（自动开/更新到 `main` 的 PR）；测试通过后合并 `main`，在 `main` 的发布提交上打 tag 并推送，即完成发布。

## 安装

**依赖**（GTNH 2.9.x 整合包已内置，通常无需额外安装；自制整合包请自行补齐）

- Minecraft 1.7.10 + Forge
- Not Enough Items（GTNH 版）
- ModularUI2
- GTNHLib
- Mixin

**步骤**

1. 关闭游戏，进入 `.minecraft/mods`
2. **备份**原有的 `gtnhplanner-*.jar`
3. **删除**原版 `gtnhplanner-0.2.0-beta.3.jar`（两个 jar 的 `modid` 相同，同时存在会冲突）
4. 把 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 放进 `mods`
5. 启动游戏。NEI 里会多出规划入口（物品列表旁的规划按钮），模组列表里显示为 **GTNH 规划器**

> 服务器端不需要安装。这是纯客户端模组。

## 汉化范围

| 项目 | 数量 |
|---|---|
| 处理的 class 文件 | 5,252 个（全部解析通过，0 错误；上游 5,242 个 + 新增 `ReasonWords`、`MachineUpdates`、`SafeRecipe`、`PlannerReturn`、`SafeOpen`、`SafeCraftRecipe`、`SafeUsageRecipe`、`SafeTargetRecipe`、`SafeItems`、`SafeInput`） |
| 有改动的 class | 283 个（279 个含字面量改动，4 个仅加兼容字段；V1.2 另将 `MultiblockRenderer` 的旧 GT5U 调用桥接到新接口） |
| 改写的字符串常量 | 3,370 处 |
| 去重后的改动词条（原文 → 译文） | **1,716 组** |
| 机器名 / 标签（`handlers.json`） | **444 个** |
| 校验通过的 JSON 数据文件 | 9 / 9 |
| 重命名的多方块机器 | 4 台（地热锅炉、大型热交换器、极强热交换器、特大终极热交换器） |
| 结构标识改动 | **0 处**（原有类名 / 方法名 / 字段名 / 描述符均未改；仅新增 `com.gtnhplanner.compat.*` 下的兼容桥接类） |

覆盖范围包括：主界面与标签页、总览栏、配方卡与抽屉卡、电力条、公式面板、机器库分类、设置面板、画布右键菜单、空状态与错误提示、社区 / 分享 / 云同步界面、教程与工具提示。

## 汉化原则

**只改显示，不动内部标识。**

- 类名、方法名、字段名、描述符、配方键、`modid`、存档字段全部保持原样
- 因此老规划、老存档、云同步、服务器配置都能继续用
- 唯一的结构改动是一处兼容字段（`PowerData$HeatExchanger.id`）：四台机器改名后，用它在内部保留原有的稳定 ID，保证图标、结构图、设置记忆和选择状态仍然命中
- 技术日志、资源 ID、调试输出、配方 map 名保持英文——这些是开发与排错用的，翻译反而会误导

## 已知边界

以下是**有意保留英文**或暂未处理的部分，不算 bug：

1. 少数机器的显示名保留英文（例如 `Steam Turbine`），因为改名会破坏内部 id / 图标映射
2. `Extreme Heat Exchanger` 作为配方表的 map key 保留英文（界面显示为中文）
3. 设置面板里 `MACHINE` / `FARM UNITS` 两个分组表头保留英文（参与内部比较）
4. `handlers.json` 中约 175 个配方 map 名称未批量翻译
5. 四种异域线圈名保留英文（Awakened Draconium、Infinity、Hypogen、Eternal）
6. 单位（`EU/t`、`L/s` 等）与 `modid`、文件名、资源路径不翻译
7. 社区公开方案的标题与说明由发布者填写，保持原文（多为英文）

## 界面预览

**从 NEI 加卡**：用 `R` / `U` 查配方，点加号或 `Shift + 点击` 直接进规划

![NEI 加卡](docs/nei-plan.jpg)

**机器库**：全部中文机器名 + 等级徽章

![机器库](docs/machine-library.jpg)

**公式与电力**：每个数字怎么来的，一眼能对

![公式面板](docs/overview.jpg)

**规划库与社区**：我的规划 / 共享给我 / 社区公开方案

![社区方案](docs/community.jpg)

## 介绍视频

5 分钟完整介绍（14 章：从 NEI 加卡、连线、算电力，到机器库、机器投影、规划库与汉化说明）：

[![GTNH 规划器 中文汉化版 · 5 分钟介绍](docs/cover.png)](https://space.bilibili.com/1545326934)

## 常见问题

**Q：装完之后游戏崩溃 / 报重复 mod？**
两个 jar 的 `modid` 都是 `gtnhplanner`，不能共存。请删掉原版 jar，只保留汉化版。

**Q：服务器要装吗？**
不用。这是纯客户端模组。

**Q：我的老规划和存档会坏吗？**
不会。汉化没有改任何内部标识，规划和存档字段与英文版完全一致。换回英文版也能正常打开。

**Q：为什么界面里还有英文？**
见上面的[已知边界](#已知边界)。这些文本要么是技术性字符串，要么改名会破坏内部逻辑。

**Q：会和英文版一起更新吗？**
本汉化按上游版本跟进。上游发布新版本后，会在本仓库发对应汉化版；版本号与上游保持一致，后缀 `-zh_CN`。

**Q：界面里看到的 bug / 翻译错误怎么反馈？**
翻译问题、漏翻、术语不统一 → 在本仓库提 issue（附截图）。
游戏逻辑 bug → 先确认英文版是否也有，若有请提到[上游仓库](https://github.com/jackwrichards/gtnh-planner-mod/issues)。

## 反馈与交流

- **Bug / 翻译问题**：本仓库 [Issues](../../issues)
- **B 站**：[原石中的矿石](https://space.bilibili.com/1545326934)
- **GTNH 中文社区**：欢迎在社区里交流产线、报问题、提建议
- **上游**：[GTNH Planner](https://github.com/jackwrichards/gtnh-planner-mod) · GTNH Discord 的 GTNH Planner 频道

## 鸣谢

- **[jackwrichards](https://github.com/jackwrichards)** — GTNH Planner 的维护者
- **[Sbancuz](https://github.com/sbancuz)** — 上游前身 [PlanNH](https://github.com/sbancuz/PlanNH) 作者，MIT 版权持有者
- **[TheYoingLad](https://github.com/TheYoingLad)** — 上游 UI 代码
- **GT New Horizons 团队** — 整合包、NEI、ModularUI2、GTNHLib
- **汉化与发布**：[原石中的矿石](https://space.bilibili.com/1545326934)（GTNH 中文社区）

## 许可证

本项目以 **MIT** 协议开源，见 [LICENSE](LICENSE)。

上游 GTNH Planner 同样使用 MIT 协议（Copyright © 2026 Sbancuz）。本汉化版是它的衍生作品，**保留上游版权声明与许可文本**，并在此一并致谢。

> 本仓库只分发汉化后的 jar 与相关说明文档，不包含对上游源码的重新授权。若你需要基于源码构建，请使用[上游仓库](https://github.com/jackwrichards/gtnh-planner-mod)。

---

## English

**GTNH Planner — unofficial Simplified Chinese localization.**

A community translation of [GTNH Planner](https://github.com/jackwrichards/gtnh-planner-mod), the in-game flowchart factory planner for GT New Horizons (Minecraft 1.7.10). UI text, machine names, tooltips and calculator panels are translated to Simplified Chinese; **no internal identifiers are changed**, so existing plans and saves keep working.

- Drop-in replacement: delete the original `gtnhplanner-*.jar` from `mods/` (same `modid`), then add `gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- Client-side only — no server mod required
- Requires Minecraft 1.7.10, Forge, NEI, ModularUI2, GTNHLib, Mixin (all bundled in GTNH 2.9.0)
- Not affiliated with the upstream authors. Report localization issues here; report upstream bugs [upstream](https://github.com/jackwrichards/gtnh-planner-mod/issues)
- MIT licensed, derived from GTNH Planner (MIT, © 2026 Sbancuz)
