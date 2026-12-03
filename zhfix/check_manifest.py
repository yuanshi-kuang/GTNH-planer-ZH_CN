import zipfile, os
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
print(zf.read("META-INF/MANIFEST.MF").decode("utf-8"))
