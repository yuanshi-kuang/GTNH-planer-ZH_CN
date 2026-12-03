# -*- coding: utf-8 -*-
import sys, os, zipfile, struct
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
for path in [os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"), os.path.join("1","zhfix","out.jar")]:
    zf=zipfile.ZipFile(path)
    cf=ClassFile.parse("com/gtnhplanner/ui/OverviewRail.class", zf.read("com/gtnhplanner/ui/OverviewRail.class"))
    e=cf.cp[2586]
    print(path, "2586 tag", e.tag, "value", getattr(e,"value",None))
    # find the ldc_w instruction and its operand
    i=cf.rest.find(b"\x13\x0a\x1a")
    if i>=0:
        idx=struct.unpack(">H", cf.rest[i+1:i+3])[0]
        print("  at",hex(i),"idx",idx,"tag",cf.cp[idx].tag,"value",getattr(cf.cp[idx],"value",None),repr(cf.cp[cf.cp[idx].value].value))
