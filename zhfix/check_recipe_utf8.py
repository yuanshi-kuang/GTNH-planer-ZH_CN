# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","backup","gtnhplanner-0.2.0-beta.3-zh_CN.pre-fix.jar"))
cf=ClassFile.parse("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class", zf.read("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class"))
e=cf.cp[2506]
print("tag",e.tag,"value",repr(e.value))
print("users", cf.utf8_users.get(2506))
# show any CP refs to 2506
for i,x in enumerate(cf.cp):
    if x is None: continue
    if x.tag in (7,8,16,19,20) and x.value==2506: print("ref tag",x.tag,i)
    if x.tag in (9,10,11,12) and isinstance(x.value,tuple) and 2506 in x.value: print("ref2",x.tag,i)
