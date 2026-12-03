import os
lines=open(os.path.join("1","zhfix","PlacementKeys_final.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "// String" in l and ("Focus" in l or "Labels" in l or "Rotate" in l or "Pick up" in l or "Hide" in l):
        out.append("---%d"%i)
        out.extend(lines[max(0,i-8):i+12])
open(os.path.join("1","zhfix","pk_ctx.txt"),"w",encoding="utf-8").write("\n".join(out))
