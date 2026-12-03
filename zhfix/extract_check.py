import zipfile, os, subprocess
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
# extract v25 overview rail for javap
zf=zipfile.ZipFile(jar)
for n in ["com/gtnhplanner/ui/OverviewRail.class","META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class"]:
    b=zf.read(n)
    out=os.path.join("1","zhfix","tmp_"+("v25_" if n.startswith("META") else "")+"OverviewRail.class")
    open(out,"wb").write(b)
print("ok")
