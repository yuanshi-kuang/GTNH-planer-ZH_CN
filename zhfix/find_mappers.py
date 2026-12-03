# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
seen=set()
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/") or n.startswith("META-INF/"): continue
    cf=ClassFile.parse(n, zf.read(n))
    for e in cf.cp:
        if e is None or e.tag not in (9,10,11): continue
        cls=cf.cp[e.value[0]]; nat=cf.cp[e.value[1]]
        if cls.tag!=7 or nat.tag!=12: continue
        cname=cf.cp[cls.value].value; mname=cf.cp[nat.value[0]].value; desc=cf.cp[nat.value[1]].value
        if "UpToReason;)Ljava/lang/String;" in str(desc):
            key=(cname,mname,desc)
            if key not in seen:
                seen.add(key); print(key)
