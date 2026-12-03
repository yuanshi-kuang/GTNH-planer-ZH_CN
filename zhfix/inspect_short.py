# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
for cls, needles in {
 "com/gtnhplanner/ui/card/RecipePicks.class":["Always infernal"],
 "com/gtnhplanner/ui/card/RecipeCard.class":["Fluid Tank","Industrial Farms","Crop Manager","Crop Managers"],
 "com/gtnhplanner/ui/gt/GtCoils.class":[" Coil Block"],
 "com/gtnhplanner/ui/RailHandle.class":["Default (double-click)"],
}.items():
    cf=ClassFile.parse(cls,zf.read(cls))
    print("###",cls)
    for u,t in cf.safe_strings():
        if any(x in t for x in needles): print(" ",repr(t))
