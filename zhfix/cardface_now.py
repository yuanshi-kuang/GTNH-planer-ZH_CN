# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cf=ClassFile.parse("com/gtnhplanner/ui/card/CardFace.class", zf.read("com/gtnhplanner/ui/card/CardFace.class"))
open(os.path.join("1","zhfix","cardface_now.txt"),"w",encoding="utf-8").write("\n".join(repr(t) for u,t in cf.safe_strings()))
