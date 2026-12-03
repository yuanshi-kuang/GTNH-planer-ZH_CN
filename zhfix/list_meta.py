import zipfile,os
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
for n in zf.namelist():
    if n.startswith("META-INF/") and not n.startswith("META-INF/versions"):
        print(n)
