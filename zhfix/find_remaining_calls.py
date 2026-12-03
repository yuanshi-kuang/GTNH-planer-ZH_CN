# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
for target in [("com/gtnhplanner/ui/card/CardFace","word"),("com/gtnhplanner/data/flowchart/balancer/UpToReason","name")]:
    print("===",target)
    for n in zf.namelist():
        if not n.endswith(".class") or not n.startswith("com/gtnhplanner/") or n.startswith("META-INF/"): continue
        cf=ClassFile.parse(n,zf.read(n))
        for e in cf.cp:
            if e is None or e.tag not in (10,11): continue
            cls=cf.cp[e.value[0]]; nat=cf.cp[e.value[1]]
            if cls.tag!=7 or nat.tag!=12: continue
            cname=cf.cp[cls.value].value; mname=cf.cp[nat.value[0]].value
            if cname==target[0] and mname==target[1]:
                print(" ",n)
