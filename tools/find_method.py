import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, iter_class_files

needle = sys.argv[1] if len(sys.argv) > 1 else "machineIcon"
for p in iter_class_files("work/orig"):
    c = ClassFile.parse(p)
    hits = []
    for i, e in enumerate(c.cp):
        if e is None:
            continue
        if e.tag == 1 and e.value == needle:
            hits.append(("utf8", i))
        elif e.tag in (10, 11):
            a, b = e.value
            nt = c.cp[b]
            name = c.cp_utf8(nt.value[0])
            if name == needle:
                cls = c.cp[a]
                owner = c.cp_utf8(cls.value)
                desc = c.cp_utf8(nt.value[1])
                hits.append((f"ref {owner}.{name}{desc}", i))
    if hits:
        print(c.this_class_name())
        for h in hits:
            print("   ", h)
