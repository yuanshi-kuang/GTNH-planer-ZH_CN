# -*- coding: utf-8 -*-
import sys, os, json, subprocess, re
changed=json.load(open(os.path.join("1","zhfix","changed.json"),encoding="utf-8"))
names=[]
for n in changed:
    if not n.startswith("com/gtnhplanner/") or not n.endswith(".class"): continue
    names.append(n[:-6].replace("/","."))
print("root classes",len(names))
import importlib.util
spec=importlib.util.spec_from_file_location("apply1", os.path.join("1","zhfix","apply1.py"))
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
src=set(mod.UI_MAP)|set(mod.EXTRA_MAP)
for t in mod.SCOPED.values(): src|=set(t)
src={s for s in src if len(s)<=40}
cmd=["javap","-classpath",os.path.join("1","zhfix","out.jar"),"-p","-c","-constants"]+names
p=subprocess.run(cmd,capture_output=True)
text=p.stdout.decode("utf-8","replace")
print("rc",p.returncode,"bytes",len(text),"err",p.stderr.decode("utf-8","replace")[:300])
lines=text.splitlines()
hits=[]
for i,l in enumerate(lines):
    m=re.search(r'// String (.*)$', l)
    if not m: continue
    s=m.group(1)
    nxt="\n".join(lines[i+1:i+7])
    if re.search(r'String\.(startsWith|endsWith|equals|contains|hashCode)', nxt):
        if s in src or s.rstrip() in src:
            hits.append((i+1,s,nxt.strip().replace("\n"," | ")[:220]))
print("hits",len(hits))
open(os.path.join("1","zhfix","comparison_hits.txt"),"w",encoding="utf-8").write("\n".join(f"{a}\t{b!r}\t{c}" for a,b,c in hits))
for h in hits[:100]: print(h)
