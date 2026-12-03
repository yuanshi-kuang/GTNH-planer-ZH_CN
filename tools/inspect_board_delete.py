import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile

for rel in [
    'com/gtnhplanner/ui/BoardSession.class',
    'META-INF/versions/25/com/gtnhplanner/ui/BoardSession.class',
]:
    c = ClassFile.parse('work/orig/' + rel)
    print('===', rel)
    for t in sorted(set(c.string_values.values())):
        if 'Delete' in t or t == "'" or 'for good' in t or 'Keep' in t:
            print(repr(t))
