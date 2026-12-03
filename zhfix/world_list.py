# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
cjk = re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
for n in zf.namelist():
    if not n.startswith("com/gtnhplanner/ui/world/") or not n.endswith(".class"): continue
    cf=ClassFile.parse(n, zf.read(n))
    texts=sorted(set(t for u,t in cf.safe_strings() if t and eng.search(t) and not cjk.search(t)))
    if texts:
        print("###",n,len(texts))
        for t in texts: print("  ",repr(t))
