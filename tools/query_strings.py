import json, sys, re
from collections import defaultdict
d = json.load(open('work/strings.json', encoding='utf-8'))
by = defaultdict(list)
for r in d['strings']:
    by[r['text']].append(r['class'])
terms = sys.argv[1:]
for t in terms:
    ex = [s for s in by if s == t]
    subs = [s for s in by if t in s] if not ex else []
    print(f'=== {t!r} exact={len(ex)}')
    for s in ex[:2]:
        print('  classes', len(by[s]), by[s][:6])
    if subs:
        print('  substr', len(subs), [x[:160] for x in sorted(subs)[:12]])
