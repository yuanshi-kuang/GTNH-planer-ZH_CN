# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]')
for cls in ["com/gtnhplanner/ui/BoardSession.class","com/gtnhplanner/ui/BoardScreen.class","com/gtnhplanner/ui/OverviewRail.class","com/gtnhplanner/ui/card/RecipeCard.class"]:
    cf=ClassFile.parse(cls,zf.read(cls))
    print("###",cls)
    for u,t in cf.safe_strings():
        if t and not cjk.search(t) and re.search(r'[A-Za-z]',t):
            print(" ",repr(t))
