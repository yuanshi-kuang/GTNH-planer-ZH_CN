# GTNH 规划器 中文汉化版 · 0.2.0-beta.3 · V1.2

**V1.2 是兼容性更新**：在 V1.1 的基础上适配 **GTNH 2.9.3**（GT5-Unofficial 5.09.54.279），同时继续兼容 **GTNH 2.9.0（RC2）～ 2.9.2**。汉化内容与 V1.1 完全一致，没有修改或新增中文词条。

## 相对 V1.1 的更新

### 1. 适配 GTNH 2.9.3，修复多方块预览崩溃

GTNH 2.9.3 将 GT5-Unofficial 升级到 5.09.54.279，其中重写了机器方块更新线程，并移除了两个旧静态方法：

- `gregtech.api.threads.RunnableMachineUpdate.isCurrentThreadEnabled()`
- `gregtech.api.threads.RunnableMachineUpdate.setCurrentThreadEnabled(boolean)`

接口迁移到了 `GTMod.proxy.getRunnableUpdateManager()` 返回的 `RunnableUpdateManager` 上。V1.1 的 `MultiblockRenderer` 仍在直接调用旧方法，在 2.9.3 中渲染多方块结构预览、机器缩略图或结构投影时会抛出：

```text
java.lang.NoSuchMethodError: gregtech.api.threads.RunnableMachineUpdate.isCurrentThreadEnabled()Z
```

**V1.2 修复方式：**

- 新增兼容桥接类 `com.gtnhplanner.compat.MachineUpdates`；
- 2.9.3 上使用新接口 `GTMod.proxy.getRunnableUpdateManager().isCurrentThreadEnabled() / setCurrentThreadEnabled(boolean)`；
- 2.9.0–2.9.2 上自动回退到旧的 `RunnableMachineUpdate` 静态方法；
- 两种接口都不存在时安全空操作，不再抛错；
- 同一份 jar 同时兼容 GTNH 2.9.0–2.9.2 与 2.9.3，不需要按整合包版本更换文件。

### 2. GTNH 2.9.3 依赖兼容性核查

已对照 GTNH 2.9.3 实际依赖版本核查 Planner 所引用的 API 与 Mixin 目标：

| 模组 | V1.1 对应版本（2.9.0） | V1.2 适配版本（2.9.3） |
|---|---|---|
| GT5-Unofficial | 5.09.54.265 | 5.09.54.279 |
| NotEnoughItems | 2.8.171 | 2.8.178 |
| ModularUI2 | 2.3.94 | 2.3.99 |
| GTNHLib | 0.11.54 | 0.11.60 |
| CodeChickenCore | 1.4.22 | 1.4.24 |
| BlockRenderer6343 | 1.4.25 | 1.4.26 |
| CropsNH | 2.0.140 | 2.0.143 |

除 GT5U 的 `RunnableMachineUpdate` 外，Planner 引用的其余方法/字段与 Mixin 目标在这些版本中均存在；BlockRenderer6343 1.4.26 的公开 API 未变，其内部也做了同一项 GT5U 适配。

### 3. 保持不变的部分

- **汉化内容**：与 V1.1 完全一致，未改动任何中文文本、机器名映射或界面词条；
- **内置数据快照**：仍为上游的 `local-2.9.0-rc-2`（175 个 recipe map、250,832 条校验配方），未改写；2.9.1–2.9.3 的新增/改动配方由游戏内 NEI 实时读取；
- **兼容性**：继续支持 GTNH 2.9.0（RC2）～ 2.9.2，无需更换旧存档或配置。

## V1.1 → V1.2 对比

| 项目 | V1.1 | V1.2 |
|---|---|---|
| GTNH 2.9.3 支持 | 不支持（多方块预览会崩溃） | 已适配 |
| GTNH 2.9.0–2.9.2 | 支持 | 继续支持 |
| 汉化文本 | 5 处混排修复、状态词中文显示映射 | 与 V1.1 完全一致 |
| jar 条目数 | 5533 | 5534（新增 `MachineUpdates.class`） |
| class 数量 | 5,243 | 5,244 |
| 改动 class | — | `MultiblockRenderer`（root + MRJ25 两份镜像） |
| 文件大小 | 15,452,859 字节 | 15,454,162 字节 |

## 兼容性

- Minecraft 1.7.10
- GTNH **2.9.0（RC2）– 2.9.3**
- 纯客户端模组，服务器无需安装；请勿与原版 `gtnhplanner-*.jar` 同时放入 `mods`。

## 安装

1. 删除 `mods` 中旧版 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 或原版 `gtnhplanner-*.jar`；
2. 将本 Release 附件 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 放入 `.minecraft/mods`；
3. 启动游戏即可，配置与存档沿用原有数据。

## 文件校验

- 文件：`gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- 大小：15,454,162 字节
- SHA-256：

```text
D8A8533AF81B6B3A7F77771F8724FA42DDCCCED3CD65058986C8AECDE6952C3D
```

## 已知说明

- V1.2 发布于 GTNH 2.9.3 适配；后续针对 issue #5、#3/#6、#7、#2、#1 的修复属于 **V1.3** 开发版内容，不包含在本版本中。
- 2.9.3 的 NEI 2.8.178 对配方界面改动较大，若遇到配方界面交互问题欢迎通过 Issues 反馈并附上 `crash-reports` / `latest.log`。

上游：<https://github.com/jackwrichards/gtnh-planner-mod>
汉化仓库：<https://github.com/yuanshi-kuang/GTNH-planer-ZH_CN>
