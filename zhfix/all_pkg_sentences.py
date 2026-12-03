# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
by=collections.defaultdict(set)
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/") or n.startswith("META-INF/"): continue
    pkg=n[len("com/gtnhplanner/"):].split("/")[0]
    cf=ClassFile.parse(n,zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        if " " in t and len(t.split())>=3:
            by[pkg].add(t)
for pkg in sorted(by,key=lambda p:-len(by[p])):
    print(f"{pkg:12s} {len(by[pkg])}")
