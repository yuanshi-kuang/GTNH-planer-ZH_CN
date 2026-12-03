import json
import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

counts = {}
for p in iter_class_files('work/localized'):
    c = ClassFile.parse(p)
    for t in c.string_values.values():
        counts[t] = counts.get(t, 0) + 1

checks = {
    '随附发送：': 1, '打开的规划 “': 1, '正在寻找玩家...': 1,
    '我的规划': 1, '共享给我': 1, '仅当 ': 1, ' 为 ': 1, ' 秒': 1,
    '公式': 1, '供给': 1, '超频': 1, '耗时': 1, '消耗': 1,
    '总览': 1, '输入': 1, '输出': 1, '实时': 1, '排列': 1,
    '非配方机器': 1, '所有类型': 1, '所有等级': 1,
    '取出单元/流体': 1, '给出单元/流体': 1, '设定': 1,
}
for k, minimum in checks.items():
    print(f'{k!r}: {counts.get(k, 0)} (need >= {minimum})')
print('total distinct localized strings:', len(counts))
print('English-only remaining human-looking samples:')
import re
samples = [t for t in counts if len(t) > 12 and re.search(r'\b(the|and|or|for|with|from|when|your|this|that|plan|machine)\b', t, re.I)]
for t in sorted(samples)[:80]:
    print(repr(t))
