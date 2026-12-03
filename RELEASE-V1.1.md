# GTNH 规划器 中文汉化版 · 0.2.0-beta.3 · V1.1

本版基于上游 **GTNH Planner 0.2.0-beta.3** 制作，汉化本地版本号为 **V1.1**。

## 本版更新

### 1. 反馈的 5 处已修

| 原显示 | 现显示 |
|---|---|
| `CLOGGED铂渣粉 has nowhere to go` | `堵塞 铂渣粉 无处可去` |
| `Placed 大型化学反应釜 at 98,13, 23` | `已放置 大型化学反应釜，坐标 98, 13, 23` |
| `Changed: open the planner to update` | `已更改：打开规划器以更新` |
| `Open the planner once` / `to see your plan here` | `先打开一次规划器` / `即可在此查看规划` |
| `Labels: off` | `标签：关` |

`CLOGGED` 实际是 `UpToReason.CLOGGED.name()` 直接画到卡片底栏的结果，不能直接改枚举名。本版新增 `ReasonWords` 只做“显示词”映射，枚举名、`valueOf`、存档键和开关映射保持原样。

### 2. 同一片区域一起补全

- 世界悬浮：`Focus: on/off`、`Labels: on/off`、`Rotate`、`Pick up`、`Remove`、`Hide`、`Removed from the world`、`A machine is there already`
- 放置 / 移动 / 移除提示：`Placed … at …`、`Moved … to …`、`Placed … here`、`Removed … from the world`、`. Taken from …`、`One is placed there already`
- 卡片状态词：`FULL / BOTTLENECK / STARVED / CLOGGED / UNUSED / LIMITED` → **满产 / 瓶颈 / 缺料 / 堵塞 / 闲置 / 受限**；`DEAD LOOP / CLOG LOCK` → **死循环 / 堵塞锁定**
- 卡片底栏句子：` has nowhere to go`、`An output has nowhere to go.`、`short of an input`、`nothing takes it`、`the line wants more`、`held back`、两个循环说明
- 小地图、维度/距离提示、`Task locations: `、`(none)`，以及总览栏悬停的状态分隔符 `.` → `：`

### 3. 覆盖面

- 改动 **168** 个 class，重写 **885** 处 `CONSTANT_String` 字面量，root 与 `META-INF/versions/25` 双份同步
- UI 内 3 个词以上的英文句子从 **326** 条降到 **6** 条
- `mcmod.info` 的 description / credits 中文化
- 新增 1 个类：`com/gtnhplanner/ui/card/ReasonWords.class`

### 4. 验证

- 5532 → 5533 个 jar 条目，只新增 `ReasonWords.class`；MANIFEST 仍在首位；`ZipFile.testzip()` 通过
- 5243 个 class 全部重新解析，0 错误
- `java -Xverify:all` 成功加载 `CardFace`、`ReasonWords`、`Minimap`、`PlacementKeys`、`LinkPicker`、`LinkTarget`、`WorldView`、`PlannerKeys`
- `ReasonWords` 的 6 个状态词用 Java 断言测试通过

## 安装

把 `gtnhplanner-0.2.0-beta.3-zh_CN.jar` 放进 `.minecraft/mods`，删除旧的同名 jar 即可。客户端需能加载 Java 8 字节码；jar 内同时保留 `META-INF/versions/25`。

## 校验

- 文件：`gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- 大小：15,452,859 字节
- SHA256：`0C45492874F22968850335C15098CFABEDD1D6F9F1AAF24937E0E7CF198160E6`

## 说明

机器名、燃料名等 `handlers.json` / `power-planner-data.json` 里的 `name` / `label` 仍作为查询键保留英文；单位、资源 ID、`gtnhplanner_*`、调试日志也保留。若你希望连这些数据表显示名一起翻译，可以继续做下一版，但需要在游戏内验证，避免查询键断裂。

上游：<https://github.com/jackwrichards/gtnh-planner-mod>  
汉化仓库：<https://github.com/yuanshi-kuang/GTNH-planer-ZH_CN>
