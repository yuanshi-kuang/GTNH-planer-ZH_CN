# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
for n in ["com/gtnhplanner/ui/card/CardFace.class","META-INF/versions/25/com/gtnhplanner/ui/card/CardFace.class"]:
    cf=ClassFile.parse(n,zf.read(n))
    print("###",n)
    for u,t in cf.safe_strings():
        if any(k in t for k in ["nowhere","short","loop","CLOG","DEAD","nowhere","running","crop","FORCED","held","wants","nothing takes","line wants"]):
            print(" ",repr(t))
