# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
rows=[]
for n in zf.namelist():
    if not n.startswith("com/gtnhplanner/ui/") or not n.endswith(".class") or n.startswith("META-INF/"): continue
    cf=ClassFile.parse(n, zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        if " " in t and not t.startswith("gtnhplanner") and "://" not in t:
            rows.append((n,t))
print("strings with spaces",len(rows),"distinct",len(set(t for _,t in rows)))
# print sentences with >=3 words
sent=[(n,t) for n,t in rows if len(t.split())>=3]
print("3+ words",len(sent),"distinct",len(set(t for _,t in sent)))
with open(os.path.join("1","zhfix","ui_sentences.txt"),"w",encoding="utf-8") as f:
    for n,t in sorted(sent):
        f.write(f"{n}\t{t!r}\n")
