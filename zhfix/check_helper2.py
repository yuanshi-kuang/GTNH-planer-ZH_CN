# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cf=ClassFile.parse("com/gtnhplanner/ui/card/ReasonWords.class", zf.read("com/gtnhplanner/ui/card/ReasonWords.class"))
open(os.path.join("1","zhfix","helper_strings.txt"),"w",encoding="utf-8").write("\n".join(repr(t) for u,t in cf.safe_strings()))
