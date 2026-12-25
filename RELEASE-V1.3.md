# 0.2.0-beta.3 · V1.3

GTNH 规划器 中文汉化版 **V1.3**，基于 V1.2 制作。本版保留 V1.2 对 **GTNH 2.9.3** 的适配（继续兼容 **GTNH 2.9.0（RC2）～ 2.9.3**），并集中修复了玩家反馈的 5 个实际 issue：2 个崩溃、1 个配方连线问题、任务看板补全汉化、内联数值输入框小键盘支持。

## 相对 V1.2 的更新

### 1. 修复钢锭等图标悬停闪退（issue #5）

GT 配方允许 `mInputs` / `mOutputs` / `mFluidInputs` / `mFluidOutputs` 中出现空槽位；V1.2 在 `GTProvider.extractGTRecipe` 中直接读取 `mInputs[i].stackSize` / `mFluidInputs[i].amount`，遇到空槽位会在 NEI 配方提示处抛：

```text
java.lang.NullPointerException: Cannot read field "field_77994_a" because "r.mInputs[i]" is null
```

V1.3 新增 `SafeRecipe` 兼容类，对物品/流体输入输出四类空槽位全部判空跳过，不再崩溃（输出为空的 `Port` 也会被丢弃）。

### 2. 修复从 NEI 配方界面返回 Planner 时崩溃（issue #3 / #6）

在 Planner 中点击配方打开 NEI 配方界面，再按 NEI 的返回键（`recipe.back`）时，NEI 会把已经 dispose 的 Planner 屏幕 `prevGui` 重新显示，触发：

```text
java.lang.IllegalStateException: Screen has been disposed
    at com.gtnhplanner.ui.BoardScreen.onResize
```

V1.3 新增 `PlannerReturn` / `SafeOpen` / `SafeCraftRecipe` / `SafeUsageRecipe` / `SafeTargetRecipe`：

- 重定向 Planner（含教程与配方打开入口）对 NEI `openRecipeGui` / `openTargetRecipe` 的调用；
- 打开配方后把 `GuiRecipe.prevGui` 换成轻量的 `PlannerReturn`；
- 返回时自动调用 `Planner.open()` 创建全新的 `BoardScreen` / `PanelManager` 并恢复规划，不再复用已 dispose 的屏幕。

### 3. 修复通配 metadata 物品无法连线（issue #7）

GT 配方输入中常见的 `minecraft:glass@32767` 是带通配 meta（`OreDictionary.WILDCARD_VALUE`）的玻璃，V1.2 的匹配只按“物品 + meta 完全相同”或 OreDictionary 判断，无法与普通的 `minecraft:glass` 输出相连。

V1.3 新增 `SafeItems`：在物品匹配/去重/哈希中把 `32767` 视为“同一物品的任意 meta”，同时保留原有 OreDictionary 与完全匹配逻辑；现在电弧炉玻璃输出可以正常连接锻造锤玻璃输入。

### 4. 任务看板 `ui/task` 页面补全汉化（issue #2）

V1.2 中任务看板的 Board / Chain 视图、列标题、侧栏字段、菜单、时间和提示仍有大量英文；同时 Java 25 变体（`META-INF/versions/25`）的 indy 字符串模板（如 `"In \x01 for \x01"`）也未汉化。

V1.3 对 root 与 `META-INF/versions/25` 两份共 18 个 `ui/task` 类做了补全：

- 状态/优先级：待办 / 进行中 / 阻塞 / 已完成、高 / 中 / 低；
- 相对时间、`在…中 N 天`、创建人信息、完成信息；
- 看板/链条视图、新建任务、任务数量、打开 / 移动 / 更多、空状态与提示；
- 任务详情侧栏（状态/备注/关联项/评论/优先级/参与者/等待任务/解锁任务/看板/时间等）与添加 / 指派 / 显示 / 复制按钮；
- 任务事项（机器、截图、位置、维度、距离、截于…）与截图相关文本；
- 内部键、枚举值、资源名、日期/正则、`toString()` 调试串与逻辑判断标记保持原样。

### 5. 内联数值输入框支持小键盘（issue #1）

V1.2 的 `InlineNumber.keyPressed` 只接受允许的 `typedChar`，在 GTNH 键盘处理下数字小键盘的按键事件字符经常不可打印，导致卡片/总览栏上的速率等数值无法用小键盘输入。

V1.3 新增 `SafeInput`：主键盘输入保持原样；小键盘按键改为按 keyCode 映射，支持数字 `0–9`、小数点、加减乘除（兼容 LWJGL2 旧键码与 GLFW 键码）；其余按键保持忽略。

## V1.2 → V1.3 对比

| 项目 | V1.2 | V1.3 |
|---|---|---|
| GTNH 版本支持 | 2.9.0（RC2）～ 2.9.3 | 2.9.0（RC2）～ 2.9.3（不变） |
| 崩溃修复 | GTNH 2.9.3 多方块预览 `NoSuchMethodError` | 追加 issue #5、#3/#6 两项崩溃修复 |
| 配方连线 | `glass@32767` 无法匹配普通玻璃（issue #7 存在） | 已修复 |
| 任务看板汉化 | 部分英文字段 / v25 模板未翻译（issue #2 存在） | 已补全 |
| 内联数值输入 | 不支持小键盘（issue #1 存在） | 已支持 |
| jar 条目数 | 5534 | 5542（新增 8 个 compat 类） |
| class 数量 | 5,244 | 5,252 |
| 相对上一版改动 | 2 个 class | 35 个既有 class + 8 个新增 class |
| 文件大小 | 15,454,162 字节 | 15,461,171 字节 |

新增的 8 个兼容类：`SafeRecipe`、`PlannerReturn`、`SafeOpen`、`SafeCraftRecipe`、`SafeUsageRecipe`、`SafeTargetRecipe`、`SafeItems`、`SafeInput`（均位于 `com.gtnhplanner.compat`，jar 根目录）。所有改动只涉及兼容桥接与常量池/文本替换，不改变原有类名、方法名、字段名、存档字段与数据格式。

## 兼容性

- Minecraft **1.7.10**
- GTNH **2.9.0（RC2）～ 2.9.3**
- 纯客户端模组，服务器无需安装；请勿与原版 `gtnhplanner-*.jar` 同时放入 `mods`。
- 内置数据快照仍为上游的 `local-2.9.0-rc-2`（未改写）；2.9.x 的新增配方由游戏内 NEI 实时读取。

## 安装

1. 删除 `mods` 中旧版 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 或原版 `gtnhplanner-*.jar`；
2. 将本 Release 附件 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 放入 `.minecraft/mods`；
3. 启动游戏即可，配置与存档沿用原有数据。

## 文件校验

- 文件：`gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- 大小：15,461,171 字节
- SHA-256：

```text
63EDCFAC6A480759FC59A27CFB585F62E2C08815BC5DE695CF11DCCCC3EB44EE
```

## 已知说明

- 本版包含 V1.1 → V1.2 的全部内容（GTNH 2.9.3 适配），并新增 V1.3 的 5 项修复；修复明细与复现方式见仓库 `V1.3-修复记录.md`。
- 如遇到问题，请在本仓库提 Issue 并附上 `crash-reports/crash-*.txt` 或 `latest.log`。

上游：<https://github.com/jackwrichards/gtnh-planner-mod>
汉化仓库：<https://github.com/yuanshi-kuang/GTNH-planer-ZH_CN>
