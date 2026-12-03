import os
lines=open(os.path.join("1","zhfix","TaskQuests.javap"),encoding="utf-8-sig").read().splitlines()
out=[]
for i,l in enumerate(lines):
    if "QuestBook.look" in l:
        out.extend(lines[max(0,i-20):i+8])
open(os.path.join("1","zhfix","tq_look.txt"),"w",encoding="utf-8").write("\n".join(out))
