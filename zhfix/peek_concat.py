import subprocess,re,os
p=os.path.join("1","zhfix","OverviewRail.javap")
txt=open(p,encoding="utf-8-sig").read()
i=txt.find("jvmdowngrader$concat$hoverLines$7")
print(txt[i-200:i+1200])
