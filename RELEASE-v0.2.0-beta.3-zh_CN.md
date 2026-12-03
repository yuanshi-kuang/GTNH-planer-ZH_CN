# GTNH 规划器 中文汉化版 · 0.2.0-beta.3

> **社区汉化，非官方版本。** 与上游作者无关，上游不为此版本提供支持。
> 上游项目：[jackwrichards/gtnh-planner-mod](https://github.com/jackwrichards/gtnh-planner-mod)（MIT）

在游戏里画产线：从 NEI 拖配方、连线，机器数量 / 超频 / 耗时 / 电力自动配平。
本版把玩家可见的界面文本翻成简体中文（少数技术性字符串按设计保留英文，见「已知边界」），**不改动任何内部标识**——老规划、老存档、服务器照常能用。

---

## 下载

| 文件 | 适用 | 大小 | SHA-256 |
|---|---|---|---|
| `gtnhplanner-0.2.0-beta.3-zh_CN.jar` | Minecraft 1.7.10 · GTNH 2.9.0（RC2） | 15,446,832 字节 | `BC280E194A66215B283824E36BAD104FF7EF62A038A3CAC0E4060E29F3A7FEF5` |

下载后建议校验：

```powershell
Get-FileHash .\gtnhplanner-0.2.0-beta.3-zh_CN.jar -Algorithm SHA256
```

```bash
sha256sum gtnhplanner-0.2.0-beta.3-zh_CN.jar
```

## 安装

1. 关闭游戏，进入 `.minecraft/mods`
2. **备份**原来的 `gtnhplanner-*.jar`
3. **删除**原版 `gtnhplanner-0.2.0-beta.3.jar`（两个 jar 的 `modid` 相同，不能共存）
4. 放入 `gtnhplanner-0.2.0-beta.3-zh_CN.jar`
5. 启动游戏 —— NEI 里会多出规划入口，模组列表显示为 **GTNH 规划器**

依赖（GTNH 2.9.0 RC2 已内置，无需额外安装）：NEI（GTNH 版）、ModularUI2、GTNHLib、Mixin。
**纯客户端模组，服务器不用装。**

## 本次汉化内容

| 项目 | 数量 |
|---|---|
| 界面词条 | **1,254 条** |
| 机器名 / 标签 | **444 个** |
| 改写的字符串常量 | 2,485 处（分布在 200 个 class） |
| 校验通过的 JSON 数据文件 | 9 / 9 |
| 重命名的多方块机器 | 4 台：地热锅炉、大型热交换器、极强热交换器、特大终极热交换器 |
| 结构标识改动 | **0 处** |

覆盖：主界面与标签页、总览栏、配方卡 / 抽屉卡、电力条、公式面板、机器库与分类、设置面板、画布右键菜单、空状态与错误提示、社区 / 分享 / 云同步界面、教程与工具提示；模组显示名改为 **GTNH 规划器**（`modid` 仍为 `gtnhplanner`）。

**汉化原则：只改显示，不动内部标识。**
类名、方法名、字段名、描述符、配方键、存档字段全部保持原样；唯一的结构改动是一处兼容字段（`PowerData$HeatExchanger.id`），用于四台机器改名后仍能命中原有图标、结构图与设置记忆。

## 已知边界

以下是**有意保留英文**或暂未处理的部分，不是 bug：

- 少数机器显示名保留英文（如 `Steam Turbine`），改名会破坏内部 id / 图标映射
- 设置面板中 `MACHINE` / `FARM UNITS` 两个分组表头保留英文（参与内部比较）
- `handlers.json` 中约 175 个配方 map 名称未批量翻译
- 四种异域线圈名保留英文（Awakened Draconium / Infinity / Hypogen / Eternal）
- 技术日志、资源 ID、调试输出、配方 map 键、单位（`EU/t`、`L/s`）不翻译
- 社区公开方案的标题由发布者填写，保持原文（多为英文）

完整说明见 README 的「已知边界」。

## 从英文版换过来会怎样

- 存档、规划文件、云同步数据：**完全兼容**，字段没有变化
- 换回英文版：同样可以正常打开
- 服务器：无需任何改动
- 多人游戏里如果队友用英文版：各自显示自己的语言，不影响逻辑

## 反馈

- 翻译问题 / 漏翻 / 术语不统一 → 在本仓库的 **Issues** 页提 issue，附截图最有效
- 游戏逻辑 bug → 先确认英文版是否也有，若有请提到[上游仓库](https://github.com/jackwrichards/gtnh-planner-mod/issues)
- 交流：GTNH 中文社区 · [B 站 @原石中的矿石](https://space.bilibili.com/1545326934)

## 鸣谢

- [jackwrichards](https://github.com/jackwrichards) — GTNH Planner 维护者
- [Sbancuz](https://github.com/sbancuz) — 上游前身 [PlanNH](https://github.com/sbancuz/PlanNH) 作者，MIT 版权持有者
- [TheYoingLad](https://github.com/TheYoingLad) — 上游 UI 代码
- GT New Horizons 团队 — 整合包、NEI、ModularUI2、GTNHLib
- 汉化与发布：原石中的矿石（GTNH 中文社区）

## License

MIT，许可证全文见仓库根目录的 **LICENSE** 文件。本版是 GTNH Planner（MIT，© 2026 Sbancuz）的衍生作品，保留上游版权声明与许可文本。

---

## English

**Unofficial Simplified Chinese localization of GTNH Planner — 0.2.0-beta.3.**

Drop-in replacement for the upstream jar (`modid` unchanged, so delete the original first).
UI text, machine names, tooltips and calculator panels are translated; **no internal identifiers were modified**, so existing plans and saves keep working.

- File: `gtnhplanner-0.2.0-beta.3-zh_CN.jar` — SHA-256 `BC280E194A66215B283824E36BAD104FF7EF62A038A3CAC0E4060E29F3A7FEF5`
- Requires Minecraft 1.7.10, Forge, NEI, ModularUI2, GTNHLib, Mixin (bundled in GTNH 2.9.0 RC2)
- Client-side only — no server mod required
- Not affiliated with the upstream authors. Localization issues → here; upstream bugs → [upstream](https://github.com/jackwrichards/gtnh-planner-mod/issues)
- MIT licensed, derived from GTNH Planner (MIT, © 2026 Sbancuz)
