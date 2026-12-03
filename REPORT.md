# GTNH Planner 0.2.0-beta.3 汉化报告

- 产物：`gtnhplanner-0.2.0-beta.3-zh_CN.jar`
- 原始备份：`backup/orig.jar`
- 生成日期：2026-11-14（第 5.21 轮）
- 适用：Minecraft 1.7.10 / GTNH，Java 8 与 Java 25 多版本类同时处理

## 1. 结论

| 检查项 | 结果 |
|---|---|
| class 解析 | 5242 / 5242，0 错误 |
| class 数量 | 5242 → 5242，0 增减 |
| 有字节改动的 class | **200**（196 个含字面量翻译/兼容常量，4 个仅兼容字段/键） |
| 修改的 `CONSTANT_String` 字面量 | **2485 处** |
| 去重后的翻译词条 | **1254 条**（另有 6 个共享显示标签重定向） |
| 自定义 JSON/数据文件 | 3 个 + `mcmod.info` |
| 模组显示名 | **GTNH 规划器**（`modid` 仍为 `gtnhplanner`） |
| 图标中文别名 | 4 个 |
| `handlers.json` 的 name/label | **444 个值** |
| 结构标识 | 既有类名/方法名/字段名/描述符 **0 处改变** |
| 新增兼容字段 | 1 个：`PowerData$HeatExchanger.id:Ljava/lang/String;`（root + MRJ25 两份） |
| `INTERNAL` / `MACHINES` / `recipes` | `recipes` 的方法名/内部键未触碰，仅 2 个公式显示 String 重定向为 **配方**；`INTERNAL`/`MACHINES` 的内部键保留，OverviewRail 的 2 个显示表头改为 **内部/机器** |
| `Tip.ACTION_PREFIXES` | **未触碰**，工具提示前缀违反 0 处 |
| JSON 语法 | 9 / 9 通过（含重复键检测） |
| MANIFEST 首位 | 是 |
| JVM 校验 | `-Xverify:all` 加载 root 与 version/25 变体均通过 |

## 2. SHA256

| 文件 | SHA256 | 大小 |
|---|---|---|
| 原始 jar | `0763F5241E3476246AD45C16E0B8F48EFDCBF2FC90E67FCB2897DFDFF68205EA` | 15,434,624 |
| 汉化 jar | `BC280E194A66215B283824E36BAD104FF7EF62A038A3CAC0E4060E29F3A7FEF5` | 15,446,832 |

目录树摘要（`verify.py` 计算）：

- 原始树：`ea85f12b964a50b91d637f6c7c660107f6213244dd4897c01abc02ce5b5a969e`
- 汉化树：`beafcd534c29be2dbacf69319a9f24f780f4b6323047bdac3dd548d29c7378f6`

## 3. 工具链

| 文件 | 作用 |
|---|---|
| `tools/classfile.py` | 严格解析 JVM class：modified UTF-8、常量池、字段/方法结构；仅允许“入边全部来自 `CONSTANT_String`”的 Utf8 重写，拒绝共享/结构性 Utf8 |
| `tools/localize.py` | 按全局/类作用域字典注入翻译；校验 `\u0001` 占位符数量与 Tip 前缀；记录统计 |
| `tools/verify.py` | 5242 class 双树解析、结构比对、常量池比对、占位符、禁用词、JSON、jar 完整性/MANIFEST 顺序 |
| `tools/build_translations.py` | 人工审校的翻译源表，生成 `tools/translations.json` |
| `tools/compat.py` | 热交换器稳定 ID、蒸汽机稳定 id、PowerPorts 稳定机器键兼容层（见第 6 节） |
| `tools/shared_labels.py` | 仅重定向与结构名共用的显示 String（`discount`、`recipes`、MRJ25 `current`、`Working.heat`、`Working.amps`、`Working.tier`），不改结构名 |
| `tools/data.py` | JSON 数据层改名、图标别名、handlers 名称 |
| `tools/pack.py` | 重打包，强制 MANIFEST 首位 |
| `tools/inventory.py`、`query_strings.py`、`check_*.py` | 盘点与审计辅助脚本 |

本轮同时修正了 `classfile.py` 的一个判定：`CONSTANT_InvokeDynamic` 的第一个操作数是 BootstrapMethods 下标，不是常量池引用；旧逻辑会把恰好等于该下标的 Utf8 误判为“被结构性引用”，从而漏翻 `Input` 等字面量。修正后安全字面量数增加 37 处。

## 4. 阶段二：UI 与悬浮窗

### 4.1 明确规定词条

以下全部按指定目标注入；同一词条在 root 与 `META-INF/versions/25` 中同步处理。

| 类别 | 源 → 目标 |
|---|---|
| 主界面 | `OVERVIEW`→`总览`、`INPUTS`→`输入`、`OUTPUTS`→`输出`、`Live`→`实时`、`Arrange`→`排列` |
| 空状态 | `Nothing to calculate yet: set a rate on a drawer, or set a machine count`→`暂无计算：请在抽屉上设置速率，或设置机器数量` |
| 社区 | `Post a copy to Community...`→`向社区发布副本...`、`Looking for players...`→`正在寻找玩家...`、`MY PLANS`→`我的规划`、`SHARED WITH ME`→`共享给我` |
| 尺寸/位置 | `Tiny`→`极小`、`Small`→`小`、`Normal`→`普通`、`Large`→`大`、`Medium`→`中`、`Huge`→`特大`、`Bottom right`→`右下`、`Top right`→`右上` |
| 开关/状态 | `Off`→`关闭`、`On`→`开启`、`Quiet`→`安静`、`Loud`→`响亮`、`Always`→`总是`、`Where you look`→`注视处`、`See-through`→`半透明`、`Solid`→`实体`、`Hidden`→`隐藏`、`When near`→`靠近时`、`Never`→`从不`、`blocks`→`方块`、`Label`→`标签` |
| 电力/配方卡 | `Amps`→`A`、`Up`→`上调`、`Down`→`下调`、`Ctrl+Wheel`→`Ctrl+滚轮`、`Shift+Wheel`→`Shift+滚轮` |
| 公式面板 | `Formulas`→`公式`、`supply`→`供给`、`overclocks`→`超频`、`time`→`耗时`、`draw`→`消耗` |
| 句子碎片 | `Only used when `→`仅当 `、` is `→` 为 `、`" s"`→`" 秒"`、`.`→`。`（仅限安全的句子上下文） |
| 发送 | `Sent with it: `→`随附发送：`、`the open plan '`→`打开的规划 “`、`the open plan '\u0001'`→`打开的规划 “\u0001”` |
| 画布说明 | `Its recipes (left-click) or uses (right-click)`→`左键配方，右键用途`、`Add a sticky note, a box or an arrow`→`添加便签、框或箭头`、`Select it (Shift-click adds to the selection)`→`选中（Shift 点击多选）`、`Pan (Shift-drag selects a box)`→`平移（Shift 拖拽框选）`、`Delete the selection (Esc deselects)`→`删除选区（Esc 取消）`、`Pan (+/- or Page Up/Down zoom)`→`缩放（+/- 或 PgUp/PgDn）` |
| 特殊卡片 | `Mode`→`模式`、`Supply`→`供给`、`Rate`→`速率`、`TAKE CELL/FLUID`→`取出单元/流体`、`GIVE CELL/FLUID`→`给出单元/流体`、`Set`→`设定` |
| 机器库分类 | `NON-RECIPE MACHINES`→`非配方机器`、`All types`→`所有类型`、`All tiers`→`所有等级` |

`EU/t`、`L/s` 保留不译（原始各 30、9 处，汉化后仍各 30、9 处）。

### 4.2 额外覆盖

除指定词条外，还翻译了主界面、设置面板、配方卡、电力条、规划标签页、总览栏、画布右键菜单、错误/空状态、部分社区/分享弹窗与教程帮助文本。完整去重词表见 `tools/translations.json`（1123 条常规词条 + 3 个共享显示标签）。

### 4.3 源文件中不存在的“逐字词条”

jar 中没有 `Mode Supply`、`Rate (c/s)`、`Fan (+/- or Page Up/Down zoom)` 这三个逐字常量；实际对应的是：

- `Mode` + `Supply` 两个独立标签；
- `Rate` 标签与速率输入控件；
- `Pan (+/- or Page Up/Down zoom)`（实际拼写为 Pan）。

以上实际常量均已按其语义翻译。没有为了匹配不存在的源串而写入无意义字面量。

## 5. 阶段三：机器库与 JSON

### 5.1 四台机器的中文名与稳定 ID

| 原 name | 中文 name | 稳定 id | 图标路径 |
|---|---|---|---|
| Thermal Boiler | 地热锅炉 | `thermal-boiler` | `.../thermal_boiler-ab3deaea4f0e.png` |
| Large Heat Exchanger | 大型热交换器 | `large-heat-exchanger` | `.../large_heat_exchanger-c1327c5407eb.png` |
| Extreme Heat Exchanger | 极强热交换器 | `extreme-heat-exchanger` | `.../extreme_heat_exchanger-f0b29c1ae1e7.png` |
| Whakawhiti Wera XL | 特大终极热交换器 | `whakawhiti-wera-xl` | `.../whakawhiti_wera_xl-7d1434771e79.png` |

改动文件：

1. `assets/gtnhplanner/power/power-planner-data.json`
   - 四台 `name` 改为中文；
   - 同时写入原英文 slug 的 `id` 字段，供兼容层读取。
2. `assets/gtnhplanner/power/machine-icons.json`
   - 在 `machines` 下新增四个中文 Key 别名，值与原 ID 图标对象完全等价，指向同一 `iconPath`；
   - 原所有 ID Key 保留。
3. `assets/gtnhplanner/machines/handlers.json`
   - 现有 Thermal Boiler、Extreme Heat Exchanger 的 `name` 与 `label` 改为中文；
   - 同步翻译线圈等级（白铜、坎塔尔合金、镍铬合金、钛铂钒、高速钢-G/S、硅岩、硅岩合金、三元金属、通流琥珀金）及 `Parallels per Tier` / `4 per Voltage Tier` 等显示值，共 **270** 个 name/label；
   - 未改 `key` / `id` / `table` / `machineType` 等查询键；`Large Heat Exchanger`、`Whakawhiti Wera XL` 在处理器数据集中没有对应记录，未伪造条目；4 个未列出的异域线圈（Awakened Draconium、Infinity、Hypogen、Eternal）保留英文。

### 5.2 电源悬停说明

`com/gtnhplanner/power/sources/*`：

- 15 个相关 class（root + version/25）中 **107 条去重源字面量、174 次写入**；
- **83 / 83 条句子型悬停说明全部译为中文**；
- 机器名、id、tier、单位、资源名保持不动；
- 说明尽量压缩在 15 个汉字内（例如 `Steam Turbine` 的说明译为 `7-9 L 蒸汽换 3 EU`）。

### 5.3 设置面板、机器设置与公式面板

- `SettingsPanel` / `SettingsSheet` 已全量翻译：`Board`、`Minimap`、`Sound`、`Pin list`、`In the world`、`Task locations`、`Controls` 分区，以及 `Size of the planner`、`Names when zoomed out`、`Cards turn simple below this zoom.`、`Scroll changes values`、`Fades the board…`、`Machine labels`、`Wire labels`、`Keys list`、`Range`、`Distance`、`Beam` 等全部标题、选项和说明。
- `Pinned settings show on the card. Click, right-click or scroll to change.` → **固定设置会显示在卡片上。单击、右键或滚轮修改。**
- 机器线圈：`Heating Coil`、`Cupronickel`、`Kanthal`、`Nichrome`、`TPV-Alloy`、`HSS-G`、`HSS-S`、`Naquadah`、`Naquadah Alloy`、`Trinium`、`Electrum Flux`，以及各 `Coil Block` 名称。
- `Parallels per Tier` → **每等级并行数**；`4 per Voltage Tier` → **每电压等级 4 个**；`4 Parallels per Voltage Tier` → **每电压等级 4 并行**。
- 公式面板：`parallels`→**并行**、`% power`→**% 功率**、` machine`→** 台机器**、`Formula`/`supply`/`overclocks`/`time`/`draw` 已中文。
- `discount` 与 `recipes` 既是显示标签，又被 `Heat.discount` / `Working.recipes` 方法名共用；MRJ25 的 `current` 也与 `NameAndType` 共用。为避免改方法名，新增 `tools/shared_labels.py`：只把对应 `CONSTANT_String` 重定向到新 UTF8（**折扣 / 配方 / 当前**），原 UTF8、方法名、字段名和字节码保持不变；这 5 个显示 String 不在 2094 个普通 UTF8 统计内。
- `Product` → **产物**；`Board` 等设置分区均已覆盖。

### 5.4 反馈与社区界面

- 反馈面板：`Send feedback`、`Bug`、`Idea`、`Help`、`What happened, and what did you expect?`、`What were you doing when it crashed?`、`What would make the planner better?`、`It becomes a public issue on GitHub.`、`Sending...`、`Send`、`Thanks! It's sent.`、`Open it`、`Copy link`、`Done`、`Write a line about it first`、`Open Discord` 等全部中文。
- 反馈附件说明：`the game log` → **游戏日志**、`the crash report` → **崩溃报告**；`the open plan ' + name + '` 的引号改为中文 “/”，` and ` → ** 和 **，最终显示为“随附发送：打开的规划 “X” 和 游戏日志。”。
- 社区页：`COMMUNITY`、`Find a plan`、`SHOWING`、`+ New plan`、`Search setups (#tag, @name)`、`My posts`、`Loading shared plans...`、`Any tier`、`Any version`、`Sort`、`Filter by highest tier`、`Filter by pack version`、`Show only the setups you posted`、`Top voted`、`Recently active`、`Newest`、`Most downloaded`、`Most machines`、`Highest power`、`Lowest power`、`Highest tier`、`Latest comment`。
- 动态单位：`cards` / `drawers` / `machines` / `tasks` 改为“张卡片 / 个抽屉 / 台机器 / 个任务”；`last open `、`m ago`、`h ago`、`d ago`、`mo ago` 改为“上次打开 / 分钟前 / 小时前 / 天前 / 个月前”。MRJ25 的拼接形式 `Up to \u0001`、`last open \u0001`、`\u0001m ago`（及 h/d/mo）也已单独翻译，因此“Up to ULV”“last open 0m ago”不会再出现英文。
- 统计表头 `MAKES`/`NEEDS`/`VOTES`/`DOWNLOADS` → 产出/需求/票数/下载；`MACHINES` 因原禁用规则保留，`OPEN` 因与结构 NameAndType 共用而保留。

### 5.5 机器库分类与全部电源机器名

`PowerGroup` 的显示标题全部中文，而枚举名不变：

| 原显示 | 汉化 |
|---|---|
| Other / OTHER | 其他 |
| Generators | 发电机 |
| Turbines / TURBINES | 涡轮机 |
| Boilers and exchangers | 锅炉与热交换器 |
| Engines / ENGINES | 引擎 |
| Solar | 太阳能 |
| Reactors / REACTORS | 反应堆 |
| Endgame / ENDGAME | 终局 |

机器库显示名（PowerSource.name）均已翻译，**id 全部保持不变**，因此图标、结构图和选择状态继续命中：

- OTHER：流体储罐、作物农场、集水器
- GENERATORS：蒸汽轮机、燃气轮机、内燃发电机、半流质发电机、酸性发电机、地热引擎、火箭引擎 F-1A
- TURBINES：大型蒸汽轮机、大型高压蒸汽轮机、大型超临界蒸汽轮机、特大蒸汽涡轮、特大高压蒸汽涡轮、特大超临界蒸汽涡轮、大型燃气轮机、特大燃气涡轮、大型等离子发电机、特大等离子涡轮
- BOILERS：小型/钢燃煤锅炉、青铜太阳能锅炉、强化岩浆锅炉、高级锅炉、大型青铜/钢/钛/钨钢锅炉、RC锅炉
- ENGINES：大型燃烧引擎、极限燃烧引擎、大型半流体燃烧器、大型火箭引擎、大型中和引擎、通用化学燃料引擎、固体氧化物燃料电池 Mk I/II
- SOLAR：太阳能塔、太阳能板（含 LV/MV/HV/EV/IV/LuV/ZPM/UV 带功率后缀）
- REACTORS：钍高温反应堆、高温气冷反应堆、液态氟化钍反应堆、核反应堆（流体模式）、核反应堆、深地热泵
- ENDGAME：大型硅岩反应堆、聚变反应堆、紧凑聚变反应堆、武德之眼、反物质锻造炉、等离子发电机、硅岩反应堆、魔法能量转换器、魔法能量吸收器、放射性同位素温差发电机
- 四台热交换器沿用第 5.1 节的中文名和稳定 id。

### 5.6 NEI 加入规划菜单

- `Add to a plan` → **加入规划**
- `add to ` → **加入 **
- `Which plan to add to?` → **加入哪个规划？**
- `Which machine to use?` → **使用哪台机器？**
- `§7Click: choose the plan (or a new one)` → **§7点击：选择规划（或新建）**
- `§7Shift-click: ` → **§7Shift+点击：**
- `Plan `、`, using `、` and the machine`、`current` 同步翻译。

### 5.7 总览栏、便签与提示前缀

- 总览栏：`Peak power: every machine running at once`、`Average power: machines running only as much as the plan needs`、`Machine count`、`Crops planted`、`Voltage tier`、`Energy hatch amps`、`Rate: the plan decides`、`average`、`machines`、`crops` 等均已中文。
- `INTERNAL`/`MACHINES` 作为 OverviewRail 显示表头改为 **内部 / 机器**；PlannerSettings、Settings、RecipeCard$Part、LibraryView 等内部键保持原样。
- 便签：`Click: write` → **点击：书写**，`Colour, text size, delete` → **颜色、字号、删除**，`Move` → **移动**。
- 提示前缀统一中文化：`§7Click:`→**§7点击：**、`§7Right-click:`→**§7右键：**、`§7Middle click:`→**§7中键：**、`§7Wheel:`→**§7滚轮：**、`§7R, U:`→**§7R、U：**、`§7Shift-click:`→**§7Shift+点击：**；组合提示中的 `Right-click: previous  Middle click: clear` 也同步为 **右键：上一个  中键：清除**。`Tip.ACTION_PREFIXES` 解析常量未改。
- `Dyson Swarm` → **戴森云**。

### 5.8 云同步与“编辑无法保存”

- `An edit could not be saved` → **一项编辑无法保存**
- `An edit to {} could not be kept on disk; it is sent anyway` → **对 {} 的编辑无法写入磁盘；仍会发送**
- `The waiting edits of {} did not read; it opens as last confirmed` → **{} 的待处理编辑读取失败；将以最后确认版本打开**
- `An edit to {} is too big for the live service ({} bytes of {} allowed) and was not sent: {} {}` → **对 {} 的编辑超出实时服务大小限制（允许 {} 字节，实际 {}），未发送：{} {}**
- `A batch for {} did not read ({}); joining again` → **{} 的批次读取失败（{}）；正在重新加入**
- `A card is too big to share and stays on this device only` → **一张卡片过大，无法共享，仅保留在此设备**
- `This plan could not be saved to your account` → **此规划无法保存到你的账户**
- `Could not write the changes to '{}'` / `Could not read the changes to '{}' into the board` → **无法将修改写入“{}” / 无法将“{}”的修改读入画布**
- `The account's sign-in ran out ({})` → **账户登录已过期（{}）**
- `The live service refused an edit to {} ({}: {})` → **实时服务拒绝对 {} 的编辑（{}：{}）**
- `The live service did not take this sign-in; plans are kept here` → **实时服务未接受此次登录；规划仍保留在本地**

所有 `{}` 占位符数量保持不变。

### 5.9 NEI 菜单的 MRJ25 拼接串与机器类型

- MRJ25：`Plan \u0001` → **规划 \u0001**，` (\u0001)` → **（\u0001）**，`\u0001, using \u0001\u0001` → **\u0001，使用 \u0001\u0001**；因此会显示为“加入 铂处完整版，使用 工业高炉（多方块）”。
- `+ New plan` → **+ 新建规划**。
- `MachineChoices`：`Multiblock` → **多方块**，`Steam` → **蒸汽**（`Steam` 若被结构枚举共用则保留）。
- `Sofc`：` L/s steam.` → ** L/s 蒸汽。**
- `An edit could not be saved` → **一项编辑无法保存**

### 5.10 删除确认与 current 标签

- `current`（MRJ25 PlanMenu）→ **当前**。该词与结构 NameAndType 共用，只重定向显示 String，方法/字段名保持不变。
- 根类 `Delete '` + 计划名 + `' for good?` → **永久删除“** + 计划名 + **”？**
- MRJ25 整串 `Delete '\u0001' for good?` → **永久删除“\u0001”？**
- `Delete it` → **删除**
- `Keep it` → **保留**
- `Delete this task for good?` → **永久删除此任务？**
- `Deleted '` → **已删除“**

### 5.11 强制/均分模式、异域线圈与备用量提示

- `Forced` → **强制**；`Split` / `Auto` → **均分 / 自动**；` (here)` → **（此处）**；`free` → **免费**；`picked up` → **已取用**。
- 线圈：`Awakened Draconium`→**觉醒龙锭**、`Infinity`→**无尽**、`Hypogen`→**海珀珍**、`Eternal`→**永恒**；连同前述 10 种线圈，`handlers.json` 共替换 **413** 个 name/label。
- `Right-click：重命名、复制、发布或删除` → **右键：重命名、复制、发布或删除**。
- 备用量提示：
  - `You set` → **你设定**
  - `at least ` / `at most ` / `exactly ` → **至少 / 至多 / 恰好**
  - `Coming in now` / `Leaving now` → **当前输入 / 当前输出**
  - `Satisfying that *forces* the plan to use more of this than it makes, so it *comes into the plan*.` → **满足该条件会强制规划消耗更多此物，使其进入规划。**
  - `Satisfying that *forces* this to be made, and nothing in the plan takes it, so it *leaves the plan*.` → **满足该条件会强制制造此物，但规划中无人接收，因此它离开规划。**
  - `You choose which machine *takes it in*.` / `*ships it out*.` → **你选择哪台机器*接收它*。/ *送出它*。**
  - ` at `、`Only the `、`and `、` more` 等拼接片段同步中文。

### 5.12 抽屉卡 Source/Supplies 与速率提示

- `Source` → **来源**，`Supplies` → **供给**。
- `Wire to a card` → **接到卡片**，`R, U` → **R、U**。
- `≥ At least` / `≤ At most` / `= Exactly` / `~ Any` → **≥ 至少 / ≤ 至多 / = 精确 / ~ 任意**。
- `The plan passes at least the rate through it.` 等三条 → **规划至少/恰好/至多按该速率通过。**
- ` at least the rate.` / ` exactly the rate.` / ` no more than the rate.` → **至少达到 / 恰好达到 / 不超过该速率。**
- `No target: the plan passes whatever its users take.` → **无目标：规划按使用者取用量通过。**
- `No target: the plan ` + ` whatever it needs.` → **无目标：规划 ** + **按所需量。**
- `No rate yet` / `Target rate` / `Rate in ` → **尚无速率 / 目标速率 / 速率（**
- ` (empty: no rule)` → **（留空：无规则）**
- `Passes` / `Reaches` / `Reaches only ` / `Takes` → **通过 / 达到 / 仅达到 / 消耗**
- `drawers` / `draws from it` / `puts in it` → **抽屉 / 从中抽取 / 放入其中**
- `Void it (trash)` / `Voided` / `Keep it (product)` / `Keep it instead` → **丢弃（垃圾桶） / 已丢弃 / 保留为产物 / 改为保留**
- `Type (2.5k, 1/3)`、`Type 2.5k, 1M or 1/3`、`Unconnected`、`Delete drawer`、`Delete this drawer`、`Buffer`、`Trash`、`Clear`、`Delete` 等均中文。
- `212.3 L/t` 的 **L/t** 是单位，保留不译；`at` 在 `Tasks` 中与结构 NameAndType 共用，未强改。

### 5.13 导向点与“数量 at 机器”连接词

- `§8Double-click: pin a dot to steer it` → **§8双击：固定一个导向点**
- `Remove it (double-click)` → **移除（双击）**
- Tip 后缀 ` (double-click)` → **（双击）**
- `BoardScreen` 中连接数量和机器名的 ` at ` → ** 于 **；因此会显示为 **0.055/t 铂盐粉 于 工业筛选机**、**0.052t 精炼铂盐粉 于 工业高炉**、**0.061t 铂金属粉 于 大型化学反应釜**。
- `Source` / `Supplies`、`Wire to a card`、`R、U` 以及 `at least / exactly / no more than` 系列已在 5.12 覆盖。

### 5.14 最终命名调整

按用户指定，以下机器显示名已统一替换；稳定 id 全部不变：

| 旧显示 | 新显示 |
|---|---|
| 真空反应堆 | **核反应堆** |
| 主动冷却核堆，接冷冻机回温 | **被动冷却核堆，接真空冷冻机冷却** |
| 和谐之眼 | **武德之眼** |
| 深地加热泵 | **深地热泵** |
| 铁路锅炉 | **RC锅炉** |
| 燃烧发电机 | **内燃发电机** |
| 半流体发电机 | **半流质发电机** |
| 酸液发电机 | **酸性发电机** |
| 火箭燃料发电机 | **火箭引擎 F-1A** |
| 铁路水塔 | **集水器** |
| 终极热交换器 XL | **特大终极热交换器** |
| XL 涡轮蒸汽轮机 | **特大蒸汽涡轮** |
| XL 涡轮高压蒸汽轮机 | **特大高压蒸汽涡轮** |
| XL 涡轮超临界蒸汽轮机 | **特大超临界蒸汽涡轮** |
| XL 涡轮燃气轮机 | **特大燃气涡轮** |
| XL 涡轮等离子轮机 | **特大等离子涡轮** |

`handlers.json` 的 `name`/`label` 同步替换后共 **413** 个值；`machineType`、`id`、`powerSource` 等内部键保持原样。

### 5.15 锅炉、模组名与安培单位

| 旧显示 | 新显示 |
|---|---|
| GTNH Planner | **GTNH 规划器** |
| 小型燃煤锅炉 | **青铜燃煤锅炉** |
| 大型燃煤锅炉 | **钢燃煤锅炉** |
| 太阳能锅炉 | **青铜太阳能锅炉** |
| 强化熔岩锅炉 | **强化岩浆锅炉** |
| 热力锅炉 | **地热锅炉** |
| 安培 | **A** |
| 1.00 一个 EV | **1.00 A EV** |

- `mcmod.info` 的 `name` 改为 **GTNH 规划器**，`modid` 仍是 `gtnhplanner`。
- 类内显示名同步改为 **GTNH 规划器**；`GTNH Planner/0.2.0-beta.3` 这类 HTTP User-Agent 保留英文，避免服务端识别变化。
- `GTNH Planner settings` 是 Forge 配置分类键，保留原样以免配置迁移失败。
- 安培相关标签改为 **A**：`能源仓 A`、`输入 A`、`A，1 或更多`；`A \u0001` 保持原英文拼接，因此显示为 **1.00 A EV**。
- `handlers.json` 仍为 **413** 个 name/label。

### 5.16 速率选项、抽屉警告与满载提示

- `Any` / `Exactly` → **任意 / 精确**（`PinRule` 的显示标签；`ANY`/`EXACT` 枚举名不变）。
- `The \u0001 drawer has a rate, but nothing is wired to it` → **“\u0001”抽屉设置了速率，但未连接任何线路**；根类片段 ` drawer has a rate, but nothing is wired to it` → ** 抽屉设置了速率，但未连接任何线路**。
- `Show me` → **显示**。
- `nothing wants more` → **没有更多需求**。
- `Running flat out` / `Every machine runs flat out.` → **满负荷运行 / 所有机器满负荷运行。**
- `The \u0001 is full.` → **\u0001 已满。**
- `FULL` 是 `UpToReason` 的枚举名，保留内部名称；卡面提示句已中文化。

### 5.17 速率决定与输入/输出精确提示

- `Rate: the plan decides` → **速率：由规划决定**
- `Set it and the machine runs so this ` → **设定后机器会运行以让此 **
- `output gives` / `input takes` → **输出给出 / 输入接收**
- ` exactly that.` → ** 该值。**
- MRJ25 整串 `Set it and the machine runs so this \u0001 exactly that.` → **设定后机器会运行以让此 \u0001 该值。**
- 因此根类拼接会显示为 **设定后机器会运行以让此 输出给出 该值。** / **设定后机器会运行以让此 输入接收 该值。**

### 5.18 Place、单位与公式片段

- `Place ` → **放置 **
- ` turns it` / ` sizes it` → ** 会使其转向 / 会调整其大小**
- ` min`（Engines / Railcraft）→ ** 分钟**
- ` s min, `（Reactors）→ ** 秒/分钟，**
- `% power` → **% 功率**
- `min(` → **最小(**
- `floor(` → **向下取整(**
- ` EU/Item` → ** EU/物品**
- `Set` 显示标签此前已译为 **设定**；`power`、`item` 作为 `BoardScreen`/`MachineControls` 的内部键时不改，只在公式/单位显示位置翻译。

### 5.19 heat/over/power/perfect/settings/turns it

- `set` 的界面文案为 **设定**；小写内部键保留。
- `heat` → **热量**
- `amps` → **A**
- `tier` → **等级**
- `over` → **以上**（` K over` → ` K 以上`）
- `power` → **功率**（`% power` → `% 功率`）
- `perfect` → **完美**（` perfect)` → ` 完美)`）
- `settings` → **设置**
- `turns it` 及 MRJ25 `\u0001 turns it` → **会使其转向**
- 后三项 `heat`/`amps`/`tier` 与 `discount`/`recipes` 一样，只重定向 `CONSTANT_String`，不改公式方法名；共享显示标签总数现为 **6 个**。

### 5.20 线圈、材料与筛选/公式函数

| 旧显示 | 新显示 |
|---|---|
| TPV合金 | **钛铂钒** |
| 琥珀金通量 | **通流琥珀金** |
| 海珀根 | **海珀珍** |
| 三钛合金 | **三元金属** |
| Item Pipe Casing | **物品管道外壳** |
| Tin / Brass / Electrum | **锡 / 黄铜 / 琥珀金** |
| Platinum / Osmium / Quantium | **铂 / 锇 / 量子合金** |
| Fluxed Electrum / Black Plutonium | **通流琥珀金 / 黑钚** |
| `Filter...` | **筛选...** |
| `pulsation filter` | **脉动过滤器** |
| `min(` / MRJ25 `min(\u0001, ⌊\u0001 / \u0001⌋)` | **最小( / 最小(\u0001, ⌊\u0001 / \u0001⌋)** |

- 线圈与材料名同步写入 `MachineControls`、`handlers.json`；`handlers.json` 的 name/label 替换数由 377 增至 **413**。
- `solenoid`/`Item Pipe Casing` 的 `solenoidCoil` 等内部键保持原样。

### 5.21 solenoid / set / over / power / perfect 相关条目

本轮按五个关键词补齐剩余显示文本；内部键、id、`machineType`、配方 map 名保持原样。

#### solenoid

| 位置 | 原显示 | 汉化 |
|---|---|---|
| `handlers.json` → `controls.solenoidCoil.label` | Solenoid | **螺线管** |
| 11 个等级 `name` | MV/HV/EV/IV/LuV/ZPM/UV/UHV/UEV/UIV/UMV Solenoid Superconductor Coil | **MV/HV/EV/IV/LuV/ZPM/UV/UHV/UEV/UIV/UMV 螺线管超导线圈** |

`controls.solenoidCoil.id`、`solenoidCoil~2`、各等级 `key` / `label`（MV、HV…）未改。

#### set

| 位置 | 原显示 | 汉化 |
|---|---|---|
| `CardPaint` 卡片未设数量时的占位 | Set | **设定** |
| `CardFace` 拼接 | ` is set exactly.` | **已精确设定。** |
| `SettingControls` 表头（电力卡） | SETTINGS / READINGS | **设置 / 读数** |
| MRJ25 `OverviewRail` | `Set on the \u0001's \u0001` | **设定于 \u0001 的 \u0001** |
| MRJ25 `OverviewRail` | `Rate set on the \u0001's \u0001` | **速率设定于 \u0001 的 \u0001** |
| MRJ25 `OverviewRail` | `§7Sets the \u0001's \u0001, as on its card` | **§7设置 \u0001 的 \u0001，与卡片一致** |
| MRJ25 `BoardScreen` | `Set: the machine runs so this \u0001 exactly its rate.` | **设定：机器运行以让此 \u0001 恰好达到该速率。** |
| `FfSettings` | ` parallels on the card not carried over` | **个并行数在卡片上未沿用** |
| `LiveOps` | `field \u0001 cannot be set` | **字段 \u0001 无法设置** |
| `SettingMemory` | `GTNH Planner: the settings last changed…` | **GTNH 规划器：每台机器上次更改的设置，供其下一张卡片使用** |
| `LibraryFeed` / `LibraryView` | `Library: could not download/import/list setup(s)` | **库：无法下载/导入/列出配置** |

#### over

| 位置 | 原显示 | 汉化 |
|---|---|---|
| `Engines` 拼接 | ` is over ` | **超过**（整句为“X 超过 Y EU/L，且需液氧增压。”） |
| `RailHandle` 拖动条提示 | Overview width | **总览宽度** |
| `PlannerKeys` | Plan over the world: on / off | **规划叠加世界：开 / 关** |
| `CropCards` 设置标签 | Overclocks | **超频次数** |
| 教学 `Script` | 含 set / over / power 的 17 条文本 | 全句中文，保留 `*强调*` 与 `\u0001` |

#### power

| 位置 | 原显示 | 汉化 |
|---|---|---|
| `CleanCardView` 世界中流程标签 | Power | **电力** |
| `Engines` 统计标签 | Power knees | **功率拐点** |
| `Endgame` 设置/统计 | Dimension power factor / Overworld factor | **维度功率系数 / 主世界系数** |
| `PowerReport` | `Underpowered: the recipe draws …` 及 MRJ25 整串 | **电力不足：配方消耗 … / 请增加安培或提高等级。** |

#### perfect

| 位置 | 原显示 | 汉化 |
|---|---|---|
| MRJ25 `Working` 公式 | ` (\u0001 perfect)` | **(\u0001 完美)** |
| `handlers.json` 机器 label | Baryonic Perfection / Absolute Baryonic Perfection Purification Unit | **重子完美 / 绝对重子完美净化单元** |
| `handlers.json` 机器 label | Helioflare Power Forge | **太阳烈焰能量锻炉** |

#### 机器说明与教学

`MachineTableEntries`、`Hile`、`PreciseAssembler`、`ExtremeEntityCrusher` 中 15 条含
over / power / set 的悬停说明全部译为中文，例如：

- `Assumes it is not overheated.` → **假设未过热。**
- `Distillery mode: 2 parallels per voltage tier for every 3 layers of height, 8 at the full 12. …` → **蒸馏模式：每 3 层高度、每电压等级 2 并行，满 12 层为 8。塔模式为 12 并行。电力来自普通能源仓；不支持多安培与激光仓。**
- `Laser source sets parallels and the recipe/overclock ceiling; it supplies no power. …` → **激光源决定并行数与配方/超频上限；它不提供电力。假设玻璃至少与源同级。UEV 及以上源允许一个多安培能源仓。**
- `Diamond spikes, with the weapon and overclocks.` → **钻石尖刺，计入武器与超频。**
- `Linked to a Well of Suffering: 400 ticks a kill, a quarter of the power, no overclock, 5000 L of XP.` → **连接苦难之井：每次击杀 400 tick，电力为四分之一，无超频，5000 L 经验。**

教学 `Script` 的 17 条相关句子在 root 与 MRJ25 中同步翻译；root 的
` zoom, and ` / ` hides it.` 拼接片段也单独译为 **可缩放，/ 可隐藏。**。

保留英文（有意）：

- `maps[134].name` 的 `Baryonic Perfection` 属于 175 个配方 map 名称层，未单独改动；
  机器显示名已用 `label` 覆盖。
- `machineType`、`id`、`machine-icons.json` 的图标键、`solenoidCoil` 等查询键不变。
- `GTNH Planner settings`（Forge 配置分类键）、`over-tier` / `under-powered`（内部告警码）保留。
- `SettingControls` 的 `MACHINE` / `FARM UNITS` 分组表头保留英文：
  `FARM UNITS`、`MACHINE` 会与 `CropCards.group()` / `GROUPS` 的返回值做 `equals` 比较，
  `OVERCLOCKING` / `HEAT` 又与字段名共用 UTF-8；翻译会破坏设置分组，故不动。
  `SETTINGS` / `READINGS` 不参与比较，已译为 **设置 / 读数**。

`handlers.json` 本轮共替换 **444** 个 name/label 值（上轮 413）。

### 5.22 machines / Move the group / Rename / Group menu / on the name

本轮补齐分组卡（`GroupCard`）与分组摘要（`GroupPaint`）的显示文本：

| 位置 | 原显示 | 汉化 |
|---|---|---|
| `GroupCard` 悬停提示 | Expand / Collapse | **展开 / 折叠** |
| `GroupCard` 悬停提示 | Resize the group | **调整分组大小** |
| `GroupCard` 悬停提示 | Move the group | **移动分组** |
| `GroupCard` 悬停提示 | `Rename on the name, expand with a double-click` | **在名称上重命名，双击展开** |
| `GroupCard` 悬停提示 | `Rename (on the name)` | **重命名（在名称上）** |
| `GroupCard` 悬停提示 | Group menu | **分组菜单** |
| 重命名对话框标题 | Group name | **分组名称** |
| 分组菜单 | Expand / Collapse | **展开 / 折叠** |
| 分组菜单 | Colour... | **颜色...** |
| 分组菜单 | `Ungroup (keeps contents)` | **取消分组（保留内容）** |
| 分组菜单 | `Delete group and contents` | **删除分组及内容** |
| 颜色子菜单 | Colour | **颜色** |
| `GroupPaint` 摘要 | `1 machine` / `\u0001 machines` / `No machines` | **1 台机器 / \u0001 台机器 / 无机器** |
| `GroupPaint` 摘要 | `Nothing goes in or out.` | **无输入或输出。** |
| `Groups.newName` 默认名 | `Group \u0001` | **分组 \u0001** |
| `MachineGroup` 默认标题 | Machine Group | **机器分组** |

- 分组菜单的 `Rename` 项此前已是 **重命名**；本轮补全其相邻提示与菜单项。
- `gtnhplanner_group`、`gtnhplanner_group_colour`、`machine_group` 等内部键、节点类型与存档键不变；root 与 MRJ25 同步。

## 6. 机器名兼容性的关键处理

仅把 JSON 的 `name` 改成中文会破坏运行时：

```java
// SteamMakers.buildExchanger
String id = exchanger.name.toLowerCase(ROOT)
        .replaceAll("[^a-z0-9]+", "-");
```

`地热锅炉`、`大型热交换器`、`极强热交换器` 都会得到 `"-"`，`特大终极热交换器` 得到 `"-xl"`。这会导致：

- 三台机器 id 冲突；
- `PowerSource.id` 变化，画布选择、`SettingMemory`、存档键失配；
- `machine-icons.json` 按稳定 id 查不到图标（闪电）；
- `StructureArt` 找不到结构图。

因此采用“名称显示中文 + 稳定 id 不变”的终极方案：

1. `PowerData$HeatExchanger` 增加一个字段 `public String id`；
2. `power-planner-data.json` 为四台机器写入原英文 slug 的 `id`；
3. `SteamMakers.buildExchanger` 中把 `getfield name`（3 字节指令）的操作数改为 `getfield id`，代码长度不变，偏移与 StackMapTable 不变；
4. `EXCHANGER_UNLOCK` 的四个显示名查找键同步中文，保证解锁等级仍能命中；
5. `machine-icons.json` 同时保留原 id 键并增加中文别名。

结果：`PowerSource.id` 仍是 `thermal-boiler`、`large-heat-exchanger`、`extreme-heat-exchanger`、`whakawhiti-wera-xl`，原图标、结构图、设置记忆和选择状态继续命中；中文别名是额外保险。

这带来了两个明确的、可审计的结构例外：

- 2 个 `PowerData$HeatExchanger.class` 各新增 1 个字段；
- 2 个 `SteamMakers.class` 各修改 1 个 2 字节 Fieldref 操作数；
- 2 个 `PowerPorts.class` 各只改 1 个 Methodref 的名称（`PowerSource.name` → `PowerSource.id`），Code 字节、偏移、StackMapTable 不变；
- 2 个 `Derived.class` 各只改 3 个非显示用 UTF8（`euPerTick`/`stats`/`warnings` → 内部占位名 `keepDerived0/1/2`），Code 字节、偏移、StackMapTable 不变。

除此之外，既有类名、方法名、字段名、描述符、访问标志、接口、Code 长度、行号表、异常表、StackMapTable 均未改。JVM 以 `-Xverify:all` 成功加载 root 与 version/25 两套变体。

### 6.1 电源卡“放下即消失”的修复

日志里的真实拒绝原因分两步暴露：

```text
[20:54:46] ... bad_op：recipes ...: power.euPerTick:
Invalid input: expected number, received undefined
[21:04:33] ... bad_op：recipes ...: power.stats:
Invalid input: expected array, received undefined
```

`铂处完整版` 是 cloud/live plan。`Derived.recipe()` 在上传前会把
`power.euPerTick`、`power.stats`、`power.warnings` 这些“派生读数”删掉，
但当前 live 服务 schema 要求三者都存在；字段被删成 `undefined` 后服务拒绝 op，
`LiveDoc` 回滚本次 add，所以卡瞬间消失。

修复：

- `Derived` 的 `POWER_READINGS` 三个键全部改为内部占位名
  （`keepDerived0/1/2`），不再匹配真实字段；
- 因此 `power.euPerTick`、`power.stats`、`power.warnings` 原样上传；
- 对照测试：原版输出 `{"power":{}}`，修复后输出
  `{"power":{"euPerTick":123.5,"stats":[],"warnings":[]}}`。

另外保留了内部稳定键加固：`PowerPorts.build` 用 `PowerSource.id()` 写
`Node.machineName`，避免中文显示名进入 `"machine"` 字段；`CardModel` 仍用
`PowerSource.name()` 显示，所以卡面仍是中文。这一项不是本次 `bad_op` 的
直接原因，但能避免同类“显示名当内部键”的隐患。

## 7. 严格验证输出

```text
VERIFY OK
classes parsed: 5242 -> 5242
classes changed: 200 (196 with string literals)
string literals changed: 2485
string references changed: 2485
JSON files valid: 9
original tree sha256: ea85f12b964a50b91d637f6c7c660107f6213244dd4897c01abc02ce5b5a969e
localized tree sha256: beafcd534c29be2dbacf69319a9f24f780f4b6323047bdac3dd548d29c7378f6
jar sha256: bc280e194a66215b283824e36bad104ff7ef62a038a3cac0e4060e29f3a7fef5
jar manifest first: yes
```

附加审计：

```text
Tip prefix constants equal: True
tooltip prefix violations: 0
INTERNAL remaining exact strings: 2
MACHINES remaining exact strings: 6
recipes remaining exact strings: 18
remaining English-looking source strings: 0
missing targets: []
```

JVM `-Xverify:all` 抽查（root 树 + jar 内 version/25 变体）：`CardPaint`、`CleanCardView`、
`SettingControls`、`Script`、`MachineTableEntries`、`Hile`、`PreciseAssembler`、
`ExtremeEntityCrusher`、`Engines`、`Endgame`、`PowerReport`、`FfSettings`、`LiveOps`、
`CardFace`、`PlannerKeys`、`GroupPaint`、`Groups`、`MachineGroup` 全部通过；
`OverviewRail`、`RailHandle`、`GroupCard` 因测试机缺少 CleanroomMC ModularUI 依赖无法加载，
但它们的改动仅为 `CONSTANT_String` 字面量，结构校验已覆盖。

## 8. 禁用项确认

| 项目 | 结论 |
|---|---|
| `INTERNAL` | 内部键未动；OverviewRail 的 2 个显示表头改为 **内部**，其余 `PlannerSettings` 键保留 |
| `MACHINES` | 内部键未动；OverviewRail 的 2 个显示表头改为 **机器**，`Settings`、`RecipeCard$Part`、`LibraryView` 等键保留 |
| `recipes` | 方法名、字段/状态键未触碰：原 `Working.recipes` 方法名和其余 18 处键保留；仅 `Working` 的 2 个公式显示 String（root + MR25）重定向为 **配方**，原 UTF8 保留 |
| `discount` | 方法名 `Heat.discount` 未改；仅 2 个公式显示 String 重定向为 **折扣** |
| `Tip.ACTION_PREFIXES` | 未触碰。`Click: `、`Left click: `、`Right click: `、`Middle click: `、`Wheel: `、`Drag: `、`Double-click: `、`R, U: ` 及其内部 LEFT/RIGHT/MIDDLE/WHEEL/DRAG/KEY 全等 |
| 工具提示前缀 | `Tip.ACTION_PREFIXES` 的解析常量 0 处改变；所有已翻译的 `§7/§8` 展示串前缀统一改为 **点击/右键/中键/滚轮/Shift+点击** 等中文，解析器遇到中文前缀时回退为 muted 行，不再破坏任何内部前缀常量 |
| 枚举名 | `Summary$Section` 的 `INPUTS`/`OUTPUTS` 是 Java enum 常量名，按“枚举名禁改”保留；玩家可见的 OverviewRail 标题已译 |
| 配方 map/table key | 未改 |
| Map Key 例外 | `SteamMakers.EXCHANGER_UNLOCK` 的 4 个“显示名查找键”随四台机器中文显示名同步；不改会导致解锁等级全部回退到 EV。该 map 仅用于热交换器解锁等级显示，不是配方/状态/存档键 |
| 共享显示 String | `Working.discount`、`Working.recipes`、MRJ25 `PlanMenu.current` 仅重定向 `CONSTANT_String`；原 UTF8、方法名、字段名、描述符、字节码均保留。这是显示层操作，不是结构改名 |

## 9. 已知边界

1. `Steam Turbine` 的机器显示名保留英文（2 处），其悬停说明已翻译；它不在“四台机器”改名清单内，改名会再次触发 id/图标问题。
2. `Extreme Heat Exchanger` 作为 `MachineTableEntries` 的配方表 map key 保留英文；显示层使用中文。
3. `handlers.json` 实际只存在 Thermal Boiler 和 Extreme Heat Exchanger 两台；另外两台无记录，未伪造。
4. `SharePanel`、`BoardSession` 中的 `"."` 同时参与 `endsWith/startsWith` 逻辑，故未改为 `。`，以免破坏句末判断；其他安全句子上下文已改为中文句号。
5. 非 UI 的技术日志、开发调试字符串、资源 ID、注册名、配方键保持英文。
6. 设置面板里的尺寸/开关枚举显示值已译；机器数据里的同名尺寸标签（如转子 `Small/Normal`）不是设置面板显示值，未全部改动，以免破坏枚举/查找键。
7. `handlers.json` 的 175 个配方 map 名称（如 `Blast Furnace`、`Baryonic Perfection`）属于独立层，本轮未批量翻译；`Baryonic Perfection` 的机器显示名由 `label` 覆盖为 **重子完美**。
8. `SettingControls` 的 `MACHINE` / `FARM UNITS` 分组表头保留英文：它们会与 `CropCards.group()` / `GROUPS` 的返回值做 `equals` 比较，翻译会改变设置分组；`OVERCLOCKING` / `HEAT` 又与字段名共用 UTF-8。同一面板的 `SETTINGS` / `READINGS`（不参与比较）已译为 **设置 / 读数**。
9. `CropCards` 的作物分组键 `MACHINE` / `FARM UNITS` 同时参与 `group()` 比对，未改；`SettingControls` 内同名表头是独立字面量，已单独翻译。

## 10. 复现

```powershell
python tools/build_translations.py
python tools/localize.py work/orig work/localized tools/translations.json
python tools/shared_labels.py work/localized
python tools/compat.py work/localized
python tools/data.py work/orig work/localized
python tools/pack.py work/localized backup/orig.jar gtnhplanner-0.2.0-beta.3-zh_CN.jar
python tools/verify.py work/orig work/localized gtnhplanner-0.2.0-beta.3-zh_CN.jar
```

原始 jar 备份在 `backup/orig.jar`；完整翻译表在 `tools/translations.json`；机器兼容说明在本报告第 6 节。
