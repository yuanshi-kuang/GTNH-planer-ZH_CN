# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections, json
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
cjk = re.compile(r'[\u4e00-\u9fff]')
eng = re.compile(r'[A-Za-z]')
def is_eng(s):
    return bool(s) and bool(eng.search(s)) and not cjk.search(s)
bypkg = collections.defaultdict(set)
where = collections.defaultdict(set)
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/"): continue
    cf = ClassFile.parse(n, zf.read(n))
    rel = n[len("com/gtnhplanner/"):]
    pkg = rel.split("/")[0]
    for u,t in cf.safe_strings():
        if is_eng(t):
            bypkg[pkg].add(t)
            where[t].add(n)
for pkg in sorted(bypkg, key=lambda p:-len(bypkg[p])):
    print(f"{pkg:12s} {len(bypkg[pkg]):5d}")
with open(os.path.join("1","zhfix","english_by_pkg.json"),"w",encoding="utf-8") as f:
    json.dump({k:sorted(v) for k,v in bypkg.items()}, f, ensure_ascii=False, indent=1)
