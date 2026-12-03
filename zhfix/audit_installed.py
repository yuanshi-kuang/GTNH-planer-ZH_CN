# -*- coding: utf-8 -*-
import sys, os, zipfile, re, hashlib
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
p=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(p)
print("size",os.path.getsize(p),"entries",len(zf.namelist()),"testzip",zf.testzip(),"first",zf.namelist()[0])
bad=[]; total=0
for n in zf.namelist():
    if n.endswith(".class"):
        total+=1
        try: ClassFile.parse(n,zf.read(n))
        except Exception as e: bad.append((n,str(e)))
print("classes",total,"parse errors",bad)
def has(n, vals):
    cf=ClassFile.parse(n,zf.read(n)); s=set(t for u,t in cf.safe_strings())
    return {v:(v in s) for v in vals}
print(has("com/gtnhplanner/ui/world/Minimap.class",["先打开一次规划器","即可在此查看规划","已更改：打开规划器以更新"]))
print(has("com/gtnhplanner/ui/world/PlacementKeys.class",["标签：开","标签：关","聚焦：开","聚焦：关"]))
print(has("com/gtnhplanner/ui/world/LinkPicker.class",["已放置 ","，坐标 ","已移动 ","。来源："]))
print(has("com/gtnhplanner/ui/card/CardFace.class",[" 无处可去","输出无处可去。","堵塞锁定","死循环"]))
print("sha",hashlib.sha256(open(p,"rb").read()).hexdigest())
