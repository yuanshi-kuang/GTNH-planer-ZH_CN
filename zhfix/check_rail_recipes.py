# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cf=ClassFile.parse("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class", zf.read("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class"))
out=[]
for u,t in cf.safe_strings():
    if "§7\x01" in t and ("." in t or "：" in t): out.append((u,repr(t)))
open(os.path.join("1","zhfix","rail_recipes.txt"),"w",encoding="utf-8").write("\n".join(f"{u} {t}" for u,t in out))
print(len(out))
