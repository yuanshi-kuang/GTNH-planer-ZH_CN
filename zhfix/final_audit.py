# -*- coding: utf-8 -*-
import sys, os, zipfile, json, re, hashlib
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
oldp=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
newp=os.path.join("1","zhfix","out.jar")
old=zipfile.ZipFile(oldp); new=zipfile.ZipFile(newp)
print("entries",len(old.namelist()),len(new.namelist()))
print("testzip",new.testzip())
print("first",new.namelist()[0])
bad=[]
for n in new.namelist():
    if n.endswith(".class"):
        try: ClassFile.parse(n,new.read(n))
        except Exception as e: bad.append((n,str(e)))
print("parse errors",bad)
# entry set
extra=set(new.namelist())-set(old.namelist())
missing=set(old.namelist())-set(new.namelist())
print("extra",extra,"missing",missing)
# reported strings should be gone from the two world classes / card face
checks={
 "com/gtnhplanner/ui/world/Minimap.class":["Open the planner once","to see your plan here","Changed: open the planner to update"],
 "com/gtnhplanner/ui/world/PlacementKeys.class":["Labels: on","Labels: off","Focus: on","Focus: off","Removed from the world","A machine is there already"],
 "com/gtnhplanner/ui/world/LinkPicker.class":["Placed "," at ","Moved ","One is placed there already"],
 "com/gtnhplanner/ui/card/CardFace.class":[" has nowhere to go","An output has nowhere to go.","CLOG LOCK","DEAD LOOP"],
}
for n,vals in checks.items():
    cf=ClassFile.parse(n,new.read(n))
    strings=set(t for u,t in cf.safe_strings())
    left=[v for v in vals if v in strings]
    print(n,"left",left)
# specific present strings
present={
 "com/gtnhplanner/ui/world/Minimap.class":["先打开一次规划器","即可在此查看规划","已更改：打开规划器以更新"],
 "com/gtnhplanner/ui/world/PlacementKeys.class":["标签：开","标签：关","聚焦：开","聚焦：关","该处已有机器","已从世界中移除"],
 "com/gtnhplanner/ui/card/CardFace.class":[" 无处可去","输出无处可去。","堵塞锁定","死循环"],
}
for n,vals in present.items():
    cf=ClassFile.parse(n,new.read(n)); strings=set(t for u,t in cf.safe_strings())
    print(n,"ok",all(v in strings for v in vals),"missing",[v for v in vals if v not in strings])
print("sha256",hashlib.sha256(open(newp,"rb").read()).hexdigest())
