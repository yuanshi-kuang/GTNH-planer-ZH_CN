# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
base="META-INF/versions/25/"
classes=[
 "com/gtnhplanner/ui/card/CardFace.class",
 "com/gtnhplanner/ui/world/Minimap.class",
 "com/gtnhplanner/ui/world/PlacementKeys.class",
 "com/gtnhplanner/ui/world/LinkPicker.class",
 "com/gtnhplanner/ui/world/LinkTarget.class",
 "com/gtnhplanner/ui/world/WorldView.class",
 "com/gtnhplanner/ui/world/PlannerKeys.class",
 "com/gtnhplanner/ui/OverviewRail.class",
]
out=[]
for c in classes:
    n=base+c
    cf=ClassFile.parse(n, zf.read(n))
    out.append("### "+n)
    for u,t in cf.safe_strings():
        out.append(f"  #{u} {t!r}")
open(os.path.join("1","zhfix","key_strings25.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
