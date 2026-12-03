# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
for target in ["UpToReason", "CardFace\$Tone"]:
    print("="*20, target)
    users_name=[]; users_valueof=[]; users_tostring=[]
    for n in zf.namelist():
        if not n.endswith(".class"): continue
        cf = ClassFile.parse(n, zf.read(n))
        # collect methodrefs: class name + nameandtype
        for i,e in enumerate(cf.cp):
            if e is None or e.tag != 10: continue
            cls = cf.cp[e.value[0]]; nat = cf.cp[e.value[1]]
            if cls.tag != 7 or nat.tag != 12: continue
            cname = cf.cp[cls.value].value
            mname = cf.cp[nat.value[0]].value
            if target.replace("\\","") in str(cname):
                if mname in ("name","valueOf","toString","values"):
                    (users_name if mname=="name" else users_valueof if mname=="valueOf" else users_tostring).append((n,cname,mname))
    print("name users", len(users_name))
    for u in users_name[:40]: print("  ",u)
    print("valueOf users", len(users_valueof))
    for u in users_valueof[:40]: print("  ",u)
    print("toString users", len(users_tostring))
    for u in users_tostring[:40]: print("  ",u)
