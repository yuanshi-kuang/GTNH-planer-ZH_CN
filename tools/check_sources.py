import re
import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

strings = set()
for p in iter_class_files('work/localized'):
    if '/power/sources/' not in p.as_posix():
        continue
    strings.update(ClassFile.parse(p).string_values.values())

# Human-readable source strings that still contain English words.  IDs, tier
# labels, item names, and units are intentionally excluded.
human = []
for s in strings:
    if not isinstance(s, str) or len(s) < 14:
        continue
    if re.search(r'\b(the|and|or|for|with|from|when|your|this|that|is|are|to|of)\b', s, re.I):
        if not re.fullmatch(r'[A-Za-z0-9 .,%/()\-]+', s):
            human.append(s)
for s in sorted(human):
    print(repr(s))
print('remaining English-looking source strings:', len(human))
