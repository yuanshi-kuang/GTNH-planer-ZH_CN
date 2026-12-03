# -*- coding: utf-8 -*-
import sys, os, zipfile, re, json, collections
sys.path.insert(0, os.path.join("1", "tools"))
from classfile import ClassFile

jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
mod = [n for n in zf.namelist() if n.endswith(".class") and (n.startswith("com/gtnhplanner/") or n.startswith("META-INF/versions/25/com/gtnhplanner/"))]
# exclude versioned duplicates for counting
root = [n for n in mod if not n.startswith("META-INF/")]
print("root mod classes", len(root), "versioned", len(mod)-len(root))
vals = collections.Counter()
where = collections.defaultdict(set)
for n in root:
    cf = ClassFile.parse(n, zf.read(n))
    for u, t in cf.safe_strings():
        vals[t] += 1
        where[t].add(n)
cjk = re.compile(r'[\u4e00-\u9fff]')
eng = re.compile(r'[A-Za-z]')
def kind(s):
    if not s: return "empty"
    if cjk.search(s): return "cjk"
    if not eng.search(s): return "symbol"
    return "eng"
groups = collections.Counter(kind(s) for s in vals)
print(groups)
engs = sorted([s for s in vals if kind(s)=="eng"], key=lambda s:(-len(s), s))
print("distinct english", len(engs))
open(os.path.join("1","zhfix","english_literals.txt"),"w",encoding="utf-8").write("\n".join(repr(s) for s in engs))
print("longest:")
for s in engs[:40]: print(" ", repr(s))
