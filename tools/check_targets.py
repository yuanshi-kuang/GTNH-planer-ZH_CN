import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

vals = []
for p in iter_class_files('work/localized'):
    c = ClassFile.parse(p)
    vals += list(c.string_values.values())
s = set(vals)
targets = [
    '总览', '输入', '输出', '实时', '排列',
    '暂无计算：请在抽屉上设置速率，或设置机器数量', '向社区发布副本...',
    '极小', '小', '普通', '大', '中', '特大', '右下', '右上', '关闭', '开启',
    '安静', '响亮', '总是', '注视处', '半透明', '实体', '隐藏', '靠近时', '从不',
    '方块', '标签', '安培', '上调', '下调', 'Ctrl+滚轮', 'Shift+滚轮',
    ' 秒', '仅当 ', ' 为 ', '。', '公式', '供给', '超频', '耗时', '消耗',
    '随附发送：', '打开的规划 “', '正在寻找玩家...', '我的规划', '共享给我',
    '左键配方，右键用途', '添加便签、框或箭头', '选中（Shift 点击多选）',
    '平移（Shift 拖拽框选）', '删除选区（Esc 取消）',
    '缩放（+/- 或 PgUp/PgDn）', '模式', '速率', '取出单元/流体',
    '给出单元/流体', '设定', '非配方机器', '所有类型', '所有等级',
    '热力锅炉', '大型热交换器', '极强热交换器', '终极热交换器 XL',
]
print('missing targets:', [t for t in targets if t not in s])
for t in ['热力锅炉', '大型热交换器', '极强热交换器', '终极热交换器 XL', '蒸汽轮机']:
    print(t, sum(1 for x in vals if x == t))
