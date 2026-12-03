import os
lines=open(os.path.join("1","zhfix","WorldView_final.javap"),encoding="utf-8-sig").read().splitlines()
out=[l for l in lines if "// String" in l]
open(os.path.join("1","zhfix","wv_strings.txt"),"w",encoding="utf-8").write("\n".join(out))
print(len(out))
