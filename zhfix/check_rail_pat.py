# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
for n in ["com/gtnhplanner/ui/OverviewRail.class","META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class"]:
    cf=ClassFile.parse(n,zf.read(n))
    for pat,label in [(b"\xb8\x09\xb8","root word"),(b"\xb8\x09\xc4","v25 word")]:
        print(n,label,cf.rest.count(pat))
