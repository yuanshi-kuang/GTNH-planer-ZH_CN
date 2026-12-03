import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from classfile import ClassFile

prefixes = ('Click: ', 'Left click: ', 'Right click: ', 'Middle click: ',
            'Wheel: ', 'Drag: ', 'Double-click: ', 'R, U: ',
            '§7Click: ', '§8Click: ', '§7Middle click: ', '§7Wheel: ',
            '§7R, U: ', '§7Left click: ', '§7Right click: ')
orig_tip = ClassFile.parse('work/orig/com/gtnhplanner/ui/popup/Tip.class')
loc_tip = ClassFile.parse('work/localized/com/gtnhplanner/ui/popup/Tip.class')
prefix_consts = {t for t in orig_tip.string_values.values() if t in prefixes}
print('Tip prefix constants equal:',
      prefix_consts == {t for t in loc_tip.string_values.values() if t in prefixes})

# The parser's exact prefix constants must survive. Display strings may now use
# Chinese prefixes; they deliberately fall back to muted tooltip rows.
bad_constants = []
for p in (loc_tip,):
    values = set(p.string_values.values())
    for pref in prefix_consts:
        if pref not in values:
            bad_constants.append(pref)
print('missing parser prefix constants:', bad_constants)

for word in ('INTERNAL', 'MACHINES', 'recipes'):
    count = 0
    for p in Path('work/localized').rglob('*.class'):
        c = ClassFile.parse(p)
        count += sum(1 for t in c.string_values.values() if t == word)
    print(word, 'remaining exact strings:', count)
