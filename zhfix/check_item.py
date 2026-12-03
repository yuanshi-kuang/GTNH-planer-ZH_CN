# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
cf=ClassFile.parse("com/gtnhplanner/ui/world/WorldView.class", zf.read("com/gtnhplanner/ui/world/WorldView.class"))
vals=[t for u,t in cf.safe_strings()]
print("item: present", "item:" in vals)
print("物品： present", "物品：" in vals)
