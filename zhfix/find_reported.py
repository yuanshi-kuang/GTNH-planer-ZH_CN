# -*- coding: utf-8 -*-
import sys, os, zipfile, re, json
sys.path.insert(0, os.path.join("1", "tools"))
from classfile import ClassFile
jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
pats = ["nowhere", "CLOG", "Placed", "planner", "Labels:", "Focus:", "Changed:"]
rows = []
for n in zf.namelist():
    if not n.endswith(".class"): continue
    if not ("com/gtnhplanner/" in n): continue
    cf = ClassFile.parse(n, zf.read(n))
    for u, t in cf.safe_strings():
        if any(p in t for p in pats):
            rows.append((n, u, t))
with open(os.path.join("1","zhfix","reported_hits.txt"), "w", encoding="utf-8") as f:
    for n,u,t in rows:
        f.write(f"{n}\t#{u}\t{t!r}\n")
print(len(rows))
for n,u,t in rows:
    print(f"{n} #{u} {t!r}")
