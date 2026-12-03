# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cf=ClassFile.parse("com/gtnhplanner/ui/card/ReasonWords.class", zf.read("com/gtnhplanner/ui/card/ReasonWords.class"))
for u,t in cf.safe_strings(): print(repr(t))
