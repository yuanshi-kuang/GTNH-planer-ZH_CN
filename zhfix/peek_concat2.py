import os
p=os.path.join("1","zhfix","OverviewRail.javap")
lines=open(p,encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "concat$hoverLines$7" in l and "private static" in l:
        out=lines[i:i+50]; break
open(os.path.join("1","zhfix","hover7.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
