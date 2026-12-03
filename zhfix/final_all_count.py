# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
by=collections.defaultdict(int)
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/") or n.startswith("META-INF/"): continue
    pkg=n[len("com/gtnhplanner/"):].split("/")[0]
    cf=ClassFile.parse(n,zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        if " " in t and len(t.split())>=3: by[pkg]+=1
print(sum(by.values()))
for k in sorted(by,key=lambda p:-by[p]): print(k,by[k])
