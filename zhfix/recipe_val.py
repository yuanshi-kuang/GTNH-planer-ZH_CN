# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","backup","gtnhplanner-0.2.0-beta.3-zh_CN.pre-fix.jar"))
cf=ClassFile.parse("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class", zf.read("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class"))
open(os.path.join("1","zhfix","recipe.txt"),"w",encoding="utf-8").write(repr(cf.cp[2505].value))
