# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/") or n.startswith("META-INF/"): continue
    cf=ClassFile.parse(n,zf.read(n))
    for u,t in cf.safe_strings():
        if t in (" 更多"," 条"):
            print(n,repr(t))
