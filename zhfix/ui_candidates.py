# -*- coding: utf-8 -*-
import sys, os, zipfile, re, collections
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
def ident(s):
    if re.match(r'^[a-z][A-Za-z0-9_]*$', s): return True
    if re.match(r'^[A-Za-z0-9_$]+\[$', s): return True
    if re.match(r'^[A-Za-z0-9_$]+\[.*\]$', s): return True
    if re.match(r'^[A-Za-z0-9_]+=$', s): return True
    if s.startswith("gtnhplanner") or s.startswith("key.") or s.startswith("ar.") or s.startswith("field_"): return True
    if "://" in s or s.startswith("/") and " " not in s: return True
    if any(x in s for x in [".json",".png",".properties",".class","config/","\u0001"]): return True
    if re.match(r'^[%\d\s.,:;+\-*/()\[\]{}]+$', s): return True
    return False
rows=[]
for n in zf.namelist():
    if not n.startswith("com/gtnhplanner/ui/") or not n.endswith(".class") or n.startswith("META-INF/"): continue
    cf=ClassFile.parse(n, zf.read(n))
    for u,t in cf.safe_strings():
        if not t or not eng.search(t) or cjk.search(t): continue
        if ident(t): continue
        rows.append((n,u,t))
rows.sort()
with open(os.path.join("1","zhfix","ui_candidates.txt"),"w",encoding="utf-8") as f:
    last=None
    for n,u,t in rows:
        if n!=last: f.write("\n### "+n+"\n"); last=n
        f.write(repr(t)+"\n")
print("candidates",len(rows),"distinct",len(set(t for _,_,t in rows)))
