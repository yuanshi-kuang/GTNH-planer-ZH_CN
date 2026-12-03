# -*- coding: utf-8 -*-
import sys, os, zipfile, struct, hashlib
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
old=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
new=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
print("entries", len(old.namelist()), len(new.namelist()))
print("testzip", new.testzip())
print("manifest first", new.namelist()[0])
bad=[]
changed=[]
for n in old.namelist():
    if n.endswith("/"): continue
    a=old.read(n); b=new.read(n)
    if a!=b:
        changed.append(n)
        if n.endswith(".class"):
            try:
                ClassFile.parse(n,b)
            except Exception as e:
                bad.append((n,repr(e)))
    elif n not in new.namelist():
        bad.append((n,"missing"))
for n in new.namelist():
    if n not in old.namelist():
        print("added", n)
        if n.endswith(".class"):
            ClassFile.parse(n,new.read(n))
print("changed entries", len(changed))
for n in changed[:40]: print(" ",n)
print("bad",bad)

cf=ClassFile.parse("com/gtnhplanner/ui/card/CardFace.class", new.read("com/gtnhplanner/ui/card/CardFace.class"))
# check the new call exists in rest
import re
print("footer new call present", b"\x19\x0b\xb8" in cf.rest)
print("old footer call present", b"\x19\x0b\xb6\x01\x54" in cf.rest)
cf2=ClassFile.parse("com/gtnhplanner/ui/OverviewRail.class", new.read("com/gtnhplanner/ui/OverviewRail.class"))
print("rail old call present", b"\xb8\x09\xb8" in cf2.rest)
