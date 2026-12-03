# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join("1", "tools"))
from classfile import ClassFile
import zipfile

jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
targets = [
 "com/gtnhplanner/ui/card/CardFace.class",
 "com/gtnhplanner/ui/world/Minimap.class",
 "com/gtnhplanner/ui/world/PlacementKeys.class",
 "com/gtnhplanner/ui/world/PlanOverlay.class",
 "com/gtnhplanner/ui/tutorial/Steps$7.class",
 "com/gtnhplanner/ui/card/RecipeCard$1.class",
]
for name in targets:
    data = zf.read(name)
    cf = ClassFile.parse(name, data)
    print("="*20, name)
    for uidx, text in cf.safe_strings():
        print(f"  #{uidx}: {text!r}")
