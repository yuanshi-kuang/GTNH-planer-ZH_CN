import re
from pathlib import Path
for p in sorted(Path('work').glob('src_*.javap')):
    lines = p.read_text(encoding='utf-8', errors='replace').splitlines()
    print('===', p.stem)
    for i, line in enumerate(lines):
        if 'PowerSource."<init>"' not in line:
            continue
        prev = lines[max(0, i-8):i]
        print('CALL at', i+1)
        for q in prev:
            if '// String' in q or 'getfield' in q or 'invokevirtual' in q:
                print('   ', q.strip())
