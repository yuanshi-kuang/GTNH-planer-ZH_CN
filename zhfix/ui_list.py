# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
cjk = re.compile(r'[\u4e00-\u9fff]')
eng = re.compile(r'[A-Za-z]')
rows=[]
for n in zf.namelist():
    if not n.endswith(".class") or not n.startswith("com/gtnhplanner/ui/"): continue
    if n.startswith("META-INF/"): continue
    cf = ClassFile.parse(n, zf.read(n))
    texts=set(t for u,t in cf.safe_strings() if t and eng.search(t) and not cjk.search(t))
    if texts:
        rows.append((n, sorted(texts)))
rows.sort()
with open(os.path.join("1","zhfix","ui_english.txt"),"w",encoding="utf-8") as f:
    for n,texts in rows:
        f.write("\n### "+n+"\n")
        for t in texts:
            f.write(repr(t)+"\n")
print("classes",len(rows),"strings",sum(len(t) for _,t in rows))
