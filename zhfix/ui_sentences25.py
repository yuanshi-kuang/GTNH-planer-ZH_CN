# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
base="META-INF/versions/25/"
rows=[]
for n in zf.namelist():
    if not n.startswith(base+"com/gtnhplanner/ui/") or not n.endswith(".class"): continue
    cf=ClassFile.parse(n, zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        if " " in t and len(t.split())>=3:
            rows.append((n[len(base):],t))
print("v25 3+ word strings",len(rows),"distinct",len(set(t for _,t in rows)))
with open(os.path.join("1","zhfix","ui_sentences25.txt"),"w",encoding="utf-8") as f:
    for n,t in sorted(rows): f.write(f"{n}\t{t!r}\n")
