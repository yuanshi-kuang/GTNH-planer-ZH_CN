# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
for tag,path in [("old",os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")),("new",os.path.join("1","zhfix","out.jar"))]:
    zf=zipfile.ZipFile(path)
    cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
    rows=set()
    for n in zf.namelist():
        if not n.startswith("com/gtnhplanner/ui/") or not n.endswith(".class"): continue
        cf=ClassFile.parse(n,zf.read(n))
        for u,t in cf.safe_strings():
            if not t or not eng.search(t) or cjk.search(t): continue
            if " " in t and len(t.split())>=3:
                rows.add(t)
    print(tag, "3+ word distinct", len(rows))
    open(os.path.join("1","zhfix","remaining_"+tag+".txt"),"w",encoding="utf-8").write("\n".join(sorted(rows)))
