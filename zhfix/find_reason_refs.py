# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
hits=[]
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/"): continue
    data=zf.read(n)
    if b"UpToReason" in data:
        hits.append(n)
print(len(hits))
for n in hits: print(n)
