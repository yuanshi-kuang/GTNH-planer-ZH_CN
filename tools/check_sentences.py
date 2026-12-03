import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

orig = {}
loc = set()
for p in iter_class_files('work/orig'):
    c = ClassFile.parse(p)
    for t in c.string_values.values():
        orig[t] = orig.get(t, 0) + 1
for p in iter_class_files('work/localized'):
    c = ClassFile.parse(p)
    loc.update(c.string_values.values())
remaining = []
for t in orig:
    if not isinstance(t, str):
        continue
    if not t.endswith(('.', '!', '?')):
        continue
    if len(t) < 20 or t.startswith(('gtnhplanner.', 'com.', 'org.', 'xyz.')):
        continue
    if t in loc:
        remaining.append(t)
for t in sorted(remaining):
    print(repr(t))
print('remaining sentences:', len(remaining))
