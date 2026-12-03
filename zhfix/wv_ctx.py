import os
lines=open(os.path.join("1","zhfix","WorldView_final.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "#621" in l:
        out.extend(lines[max(0,i-18):i+25])
open(os.path.join("1","zhfix","wv_ctx.txt"),"w",encoding="utf-8").write("\n".join(out))
