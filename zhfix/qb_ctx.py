import os
lines=open(os.path.join("1","zhfix","QuestBook.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "// String" in l:
        out.append("---%d %s"%(i,l.strip()))
        out.extend(lines[max(0,i-4):i+8])
open(os.path.join("1","zhfix","qb_ctx.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
