import os
lines=open(os.path.join("1","zhfix","PlannerKeys_final.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "String （无）" in l or "String (none)" in l:
        out.extend(lines[max(0,i-10):i+12])
open(os.path.join("1","zhfix","pk_none.txt"),"w",encoding="utf-8").write("\n".join(out))
