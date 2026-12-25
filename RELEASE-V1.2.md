# GTNH 规划器 中文汉化版 · 0.2.0-beta.3 · V1.2（适配 GTNH 2.9.3）

本版基于上游 **GTNH Planner 0.2.0-beta.3** 与汉化 **V1.1** 制作，汉化本地版本号为 **V1.2**，目标是完整适配 **GTNH 2.9.3**（GT5-Unofficial **5.09.54.279**），同时继续保持对 **GTNH 2.9.0（RC2）～ 2.9.2** 的兼容。

> 测试状态：代码与字节码校验已通过，等待在 GTNH 2.9.3 客户端内手动实测。

## 本版更新

### 1. 修复 GTNH 2.9.3 下多方块预览崩溃

GT5-Unofficial 5.09.54.279 重写了机器方块更新线程系统，**删除了**：

- `gregtech.api.threads.RunnableMachineUpdate.isCurrentThreadEnabled()Z`
- `gregtech.api.threads.RunnableMachineUpdate.setCurrentThreadEnabled(Z)V`

并把它们迁移到 `GTMod.proxy.getRunnableUpdateManager()` 返回的 `RunnableUpdateManager` 上（`isCurrentThreadEnabled()` / `setCurrentThreadEnabled(boolean)`）。GTNH 2.9.1（5.09.54.275）、2.9.2（5.09.54.277）尚未删除该方法，因此只有 2.9.3 会触发。

Planner 的 `com.gtnhplanner.ui.gt.MultiblockRenderer` 在渲染多方块结构预览 / 投影时直接调用旧静态方法（用于临时暂停后台机器更新）。在 2.9.3 上会抛出：

```text
java.lang.NoSuchMethodError: gregtech.api.threads.RunnableMachineUpdate.isCurrentThreadEnabled()Z
```

进而影响 `MultiblockPictures`（机器/多方块缩略图、结构图片）与 `StructureGhostBuilder` / `StructureGhosts`（结构投影）。

**V1.2 处理方式**：

- 新增兼容桥接类 `com.gtnhplanner.compat.MachineUpdates`（java 8 字节码，位于 jar 根目录）。
- `MultiblockRenderer` 的 **root** 与 **`META-INF/versions/25`** 两个变体中的 4 处 `CONSTANT_Methodref`（2 个方法 × 2 个 class）全部重定向到 `MachineUpdates.isCurrentThreadEnabled()Z` / `MachineUpdates.setCurrentThreadEnabled(Z)V`，不改动任何字节码偏移、栈映射帧或异常表。
- `MachineUpdates` 运行时惰性解析：
  1. 优先使用 2.9.3+ 的新接口：`GTMod.proxy.getRunnableUpdateManager().isCurrentThreadEnabled()` / `.setCurrentThreadEnabled(boolean)`；
  2. 若没有该接口（2.9.0–2.9.2），回退到旧的 `RunnableMachineUpdate` 静态方法；
  3. 两者都不存在时安全空操作（返回 `false` / 不执行），不再抛错。
- 配套的 BlockRenderer6343 1.4.26 也做了同样的 GT5U 适配，其公开 API 未变，Planner 对 `blockrenderer6343` 的调用无需调整。

### 2. GTNH 2.9.3 依赖变化核查

对 2.9.0 → 2.9.3 变更日志中与 Planner 有关的更新做了逐项核对：

| 模组 | 2.9.0 | 2.9.3 | 结论 |
|---|---|---|---|
| GT5-Unofficial | 5.09.54.265 | 5.09.54.279 | 仅 `RunnableMachineUpdate` 两个静态方法被删除，已用桥接修复；其余 Planner 引用的 GT5/GT++ 成员（`RecipeMap`、`GTRecipe`、`OverclockCalculator`、`GTNEIDefaultHandler` 等）全部存在 |
| NotEnoughItems | 2.8.171 | 2.8.178 | Planner 引用的方法/字段与 Mixin 目标均存在（含新配方界面改动、`GuiOverlayButton.handlerRef` 移到父类 `GuiRecipeButton`，JVM 解析仍可达） |
| ModularUI2 | 2.3.94 | 2.3.99 | 引用的 API 与 Mixin 目标（`GuiContext.updateState`、`ModularUINEIGuiHandler.hideItemPanelSlot`）均存在 |
| GTNHLib | 0.11.54 | 0.11.60 | 引用成员全部存在 |
| CodeChickenCore | 1.4.22 | 1.4.24 | 引用成员全部存在 |
| BlockRenderer6343 | 1.4.25 | 1.4.26 | 公开 API 未变，内部已同步适配 GT5U 新接口 |
| CropsNH | 2.0.140 | 2.0.143 | 引用成员全部存在 |
| AspectRecipeIndex / BetterQuesting / Botania / BloodMagic / EnderIO / ForestryMC / Galacticraft / AE2FluidCraft / Thaumic 系列 | 略 | 略 | 变更均为修复、本地化与 NEI 展示，未发现破坏 Planner 所依赖 API 的改动 |

> 说明：NEI 2.8.178 对配方界面（`GuiRecipe`、`GuiOverlayButton`、配方页管理器等）改动较大；静态签名均兼容，但配方界面交互（覆盖按钮、配方页导航、收藏/书签、拖拽加卡等）仍建议在 2.9.3 客户端内实际点击验证。

### 3. 数据快照说明

`assets/gtnhplanner/machines/handlers.json` 内置数据集仍为上游发布的 `local-2.9.0-rc-2`（2026-10-16 生成，175 个 recipe map、校验 250,832 条配方）；V1.2 未伪造或改写该数据。2.9.1–2.9.3 的 GT5 配方/NEI 增删会由游戏内 NEI 实时读取，不受影响；但若你发现 2.9.3 新增内容缺少机器/等级元数据，需要上游重新生成数据集。

## 覆盖范围

- 改动 class：`com/gtnhplanner/ui/gt/MultiblockRenderer.class`、`META-INF/versions/25/com/gtnhplanner/ui/gt/MultiblockRenderer.class`（各重定向 2 处方法引用）
- 新增 class：`com/gtnhplanner/compat/MachineUpdates.class`（1 个）
- jar 条目：5533 → **5534**，只新增上述 1 个条目；`META-INF/MANIFEST.MF` 仍在首位
- 汉化文本、中文词条、机器名等与 V1.1 完全一致，未改动

## 验证

- `ZipFile.testzip()` 通过；**5534** 个条目
- 5244 个 class 全部用严格解析器重新解析，0 错误
- `javap -c` 确认 root 与 `META-INF/versions/25` 两个 `MultiblockRenderer` 的 4 处调用均已指向 `MachineUpdates`
- `MachineUpdates` 单独编译为 Java 8 字节码（major 52）
- 用桩类做了 3 组运行测试：
  - 模拟 2.9.3 `GTMod.proxy.getRunnableUpdateManager()`：正确读写管理器状态
  - 模拟 2.9.0–2.9.2 旧 `RunnableMachineUpdate` 静态方法：正确回退
  - 两者都不存在：安全空操作，不抛异常
- 以真实 GT5U 5.09.54.279 jar 核对：`GTMod.proxy`（public static `GTProxy`）、`GTProxy.getRunnableUpdateManager()`（public）、`RunnableUpdateManager.isCurrentThreadEnabled()` / `setCurrentThreadEnabled(boolean)`（public）均存在
- 以 NEI 2.8.178、ModularUI2 2.3.99、GTNHLib 0.11.60、CodeChickenCore 1.4.24、BlockRenderer6343 1.4.26、CropsNH 2.0.143 的 jar 逐项核对 Planner 常量池引用：无缺失成员
- 未在真实 GTNH 2.9.3 客户端内启动测试（待手动实测）

## 安装

把 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 放进 `.minecraft/mods`，删除旧的同名 jar（以及原版 `gtnhplanner-*.jar`）即可。客户端需能加载 Java 8 字节码；jar 内同时保留 `META-INF/versions/25`。纯客户端模组，服务器无需安装。

## 校验

- 文件：`gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- 大小：15,454,162 字节
- SHA256：`D8A8533AF81B6B3A7F77771F8724FA42DDCCCED3CD65058986C8AECDE6952C3D`

## 复现

```bash
# 从 V1.1 jar（tag v0.2.0-beta.3-zh_CN-V1.1）重新生成
javac --release 8 -encoding UTF-8 -d zhfix/classes zhfix/src/com/gtnhplanner/compat/MachineUpdates.java
python zhfix/apply293.py <V1.1 jar> zhfix/out293.jar
```

上游：<https://github.com/jackwrichards/gtnh-planner-mod>
汉化仓库：<https://github.com/yuanshi-kuang/GTNH-planer-ZH_CN>
