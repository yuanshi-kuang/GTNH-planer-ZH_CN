# -*- coding: utf-8 -*-
import sys, os, zipfile, re
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
path=os.path.join("1","zhfix","out.jar")
zf=zipfile.ZipFile(path)
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
rows={}
for n in zf.namelist():
    if not n.startswith("com/gtnhplanner/ui/") or not n.endswith(".class"): continue
    cf=ClassFile.parse(n,zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        rows.setdefault(t,set()).add(n)
print("remaining distinct",len(rows))
# filter internal-ish
def internal(s):
    if s.startswith("gtnhplanner") or s.startswith("key.") or s.startswith("ar.") or s.startswith("field_"): return True
    if "://" in s or ".json" in s or ".png" in s or ".properties" in s: return True
    if re.match(r'^[a-z][A-Za-z0-9_]*$', s): return True
    if re.match(r'^[A-Za-z0-9_$]+\[', s): return True
    if re.match(r'^[A-Za-z0-9_]+=$', s): return True
    if re.match(r'^[%\d\s.,:;+\-*/()\[\]{}]+$', s): return True
    return False
cand={t:v for t,v in rows.items() if not internal(t)}
print("candidates",len(cand))
out=[]
for t in sorted(cand, key=lambda x:(-len(x),x)):
    out.append(repr(t)+"  :: "+",".join(sorted(x.split("/")[-1] for x in cand[t])))
open(os.path.join("1","zhfix","remaining_short.txt"),"w",encoding="utf-8").write("\n".join(out))
