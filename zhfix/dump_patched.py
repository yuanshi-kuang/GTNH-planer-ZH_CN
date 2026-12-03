# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
classes=["com/gtnhplanner/ui/world/Minimap.class","com/gtnhplanner/ui/world/PlacementKeys.class","com/gtnhplanner/ui/world/LinkPicker.class","com/gtnhplanner/ui/world/LinkTarget.class","com/gtnhplanner/ui/world/WorldView.class","com/gtnhplanner/ui/world/PlannerKeys.class","com/gtnhplanner/ui/card/CardFace.class"]
out=[]
for n in classes:
    cf=ClassFile.parse(n,zf.read(n))
    out.append("### "+n)
    for u,t in cf.safe_strings():
        out.append(f"  #{u} {t!r}")
open(os.path.join("1","zhfix","patched_strings.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
