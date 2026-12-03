import zipfile,os
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
out=os.path.join("1","zhfix","v25")
os.makedirs(out,exist_ok=True)
zf=zipfile.ZipFile(jar)
for n in zf.namelist():
    if n.startswith("META-INF/versions/25/com/gtnhplanner/ui/card/CardFace") or n.startswith("META-INF/versions/25/com/gtnhplanner/data/flowchart/balancer/UpToReason"):
        rel=n[len("META-INF/versions/25/"):]
        p=os.path.join(out,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
        open(p,"wb").write(zf.read(n))
print("ok")
