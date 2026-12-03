# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]')
for n in ["com/gtnhplanner/ui/card/CardFace.class"]:
    cf=ClassFile.parse(n,zf.read(n))
    print("###",n)
    for u,t in cf.safe_strings():
        if t and not cjk.search(t) and re.search(r'[A-Za-z]',t):
            print(" ",repr(t))
