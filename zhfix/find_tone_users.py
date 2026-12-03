# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
out=[]
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/"): continue
    cf = ClassFile.parse(n, zf.read(n))
    texts=set()
    for e in cf.cp:
        if e is not None and e.tag==1 and isinstance(e.value,str): texts.add(e.value)
    if any("CardFace$Tone" in t for t in texts):
        out.append(n)
print(len(out))
for n in out: print(n)
