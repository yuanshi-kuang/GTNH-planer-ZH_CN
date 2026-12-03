import os
lines=open(os.path.join("1","zhfix","BoardSession.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if 'String Plan ' in l or 'String  copy' in l or 'String Leave it' in l:
        out.append("--- %d"%(i+1))
        out.extend(lines[max(0,i-6):i+10])
open(os.path.join("1","zhfix","bs_ctx.txt"),"w",encoding="utf-8").write("\n".join(out))
