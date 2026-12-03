import json
import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from classfile import ClassFile

checks = {
    'com/gtnhplanner/ui/popup/SettingsPanel.class': [
        '画布', '大小', '设置规划器的大小。', '缩小时显示名称', '机器标签', '范围',
        '距离', '光柱', '操作与快捷键', '导览', '按键绑定', '设置',
    ],
    'com/gtnhplanner/ui/card/SettingsSheet$Body.class': [
        '固定设置会显示在卡片上。单击、右键或滚轮修改。',
    ],
    'com/gtnhplanner/machines/web/MachineControls.class': [
        '加热线圈', '白铜', '坎塔尔合金', '镍铬合金', 'TPV合金', '高速钢-G',
        '高速钢-S', '硅岩', '硅岩合金', '三钛合金', '琥珀金通量',
    ],
    'com/gtnhplanner/machines/web/Working.class': [
        '折扣', '并行', '配方', '供给', '超频', '耗时', '消耗',
    ],
    'com/gtnhplanner/ui/card/PowerPanel.class': [
        '输入', '输出', '等级', '上调', '下调', '单击，滚轮向上',
        '右键，滚轮向下', '消耗', '耗时', '配方/秒', '每配方',
    ],
    'com/gtnhplanner/ui/BoardScreen.class': ['输入', '输出'],
    'com/gtnhplanner/ui/drawer/DrawerCard.class': ['产物'],
}
for rel, texts in checks.items():
    c = ClassFile.parse('work/localized/' + rel)
    values = set(c.string_values.values())
    missing = [t for t in texts if t not in values]
    print(rel, 'MISSING:', missing if missing else 'none')

h = json.loads(Path('work/localized/assets/gtnhplanner/machines/handlers.json').read_text('utf-8'))
print('coil labels:', [x['label'] for x in h['coils']])
print('heating label:', h['controls']['heatingCoil']['label'])
print('parallel:', h['controls']['voltageParallel~2']['label'],
      h['controls']['voltageParallel~2']['tiers'][0]['label'])
