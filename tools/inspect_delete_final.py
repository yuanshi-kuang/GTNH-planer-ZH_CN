import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile

for rel in [
    'com/gtnhplanner/ui/BoardSession.class',
    'META-INF/versions/25/com/gtnhplanner/ui/BoardSession.class',
    'com/gtnhplanner/ui/task/TaskPanel.class',
]:
    c = ClassFile.parse('work/localized/' + rel)
    print('===', rel)
    for t in sorted(set(c.string_values.values())):
        if '删除' in t or '保留' in t or 'good' in t or t == "'":
            print(repr(t))
