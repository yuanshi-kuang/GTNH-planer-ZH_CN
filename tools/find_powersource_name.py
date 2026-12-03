import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

for p in iter_class_files('work/orig'):
    c = ClassFile.parse(p)
    hits = []
    for i, e in enumerate(c.cp):
        if e is None or e.tag not in (10, 11):
            continue
        cls, nt = e.value
        owner = c.cp_utf8(c.cp[cls].value)
        name = c.cp_utf8(c.cp[nt].value[0])
        desc = c.cp_utf8(c.cp[nt].value[1])
        if owner == 'com/gtnhplanner/power/PowerSource' and name == 'name':
            hits.append((i, desc))
    if hits:
        print(c.this_class_name(), hits)
