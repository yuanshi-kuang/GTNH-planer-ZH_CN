# -*- coding: utf-8 -*-
import sys, os, zipfile, struct
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
for n, pats in {
 "com/gtnhplanner/ui/card/CardFace.class": [("aload11+nv340", b"\x19\x0b\xb6\x01\x54")],
 "META-INF/versions/25/com/gtnhplanner/ui/card/CardFace.class": [("aload11+nv340", b"\x19\x0b\xb6\x01\x54")],
 "com/gtnhplanner/ui/OverviewRail.class": [("invokestatic2488", b"\xb8\x09\xb8"), ("ldcw2586", b"\x13\x0a\x1a")],
}.items():
    cf=ClassFile.parse(n, zf.read(n))
    print(n, "rest", len(cf.rest))
    for label, pat in pats:
        print(" ", label, cf.rest.count(pat), [hex(i) for i in range(len(cf.rest)) if cf.rest.startswith(pat,i)][:10])
