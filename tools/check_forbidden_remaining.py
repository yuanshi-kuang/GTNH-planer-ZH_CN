import sys
sys.path.insert(0, 'tools')
from classfile import ClassFile, iter_class_files

counts = {}
where = {}
for p in iter_class_files('work/localized'):
    c = ClassFile.parse(p)
    for t in c.string_values.values():
        counts[t] = counts.get(t, 0) + 1
        where.setdefault(t, set()).add(c.this_class_name())
for t in ['OVERVIEW','INPUTS','OUTPUTS','Live','Arrange','Nothing to calculate yet: set a rate on a drawer, or set a machine count','Post a copy to Community...','Tiny','Small','Normal','Large','Medium','Huge','Bottom right','Top right','Off','On','Quiet','Loud','Always','Where you look','See-through','Solid','Hidden','When near','Never','blocks','Label','Amps','Up','Down','Ctrl+Wheel','Shift+Wheel','Only used when ',' is ','Formulas','supply','overclocks','time','draw','Sent with it: ','Looking for players...','MY PLANS','SHARED WITH ME','Its recipes (left-click) or uses (right-click)','Add a sticky note, a box or an arrow','Select it (Shift-click adds to the selection)','Pan (Shift-drag selects a box)','Delete the selection (Esc deselects)','Pan (+/- or Page Up/Down zoom)','Mode Supply','Rate (c/s)','TAKE CELL/FLUID','GIVE CELL/FLUID','Set','NON-RECIPE MACHINES','All types','All tiers','Thermal Boiler','Large Heat Exchanger','Extreme Heat Exchanger','Whakawhiti Wera XL','Steam Turbine','INTERNAL','MACHINES','recipes']:
    if counts.get(t):
        print(f'{t!r}: {counts[t]} remaining in {sorted(where[t])[:10]}')
