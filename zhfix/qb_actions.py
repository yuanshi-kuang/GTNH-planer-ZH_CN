import os
lines=open(os.path.join("1","zhfix","QuestBook.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "// String" in l and ("打开条目" in l or "阅读条目" in l or "跟随任务书" in l):
        out.append("---%d %s"%(i,l.strip()))
        out.extend(lines[max(0,i-8):i+12])
open(os.path.join("1","zhfix","qb_actions.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
