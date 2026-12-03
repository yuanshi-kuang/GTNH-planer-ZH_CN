# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
for pkg in ["machines","power","client","data","library"]:
    rows=[]
    for n in zf.namelist():
        if not n.endswith(".class") or not n.startswith("com/gtnhplanner/"+pkg+"/") or n.startswith("META-INF/"): continue
        cf=ClassFile.parse(n,zf.read(n))
        for u,t in cf.safe_strings():
            if not t or not eng.search(t) or cjk.search(t): continue
            if re.match(r'^[A-Z].*[.!?]$', t) and len(t.split())>=3:
                rows.append((n.split("/")[-1],t))
    print(pkg,len(rows),len(set(t for _,t in rows)))
    with open(os.path.join("1","zhfix","sent_"+pkg+".txt"),"w",encoding="utf-8") as f:
        for n,t in sorted(rows): f.write(f"{n}\t{t!r}\n")
