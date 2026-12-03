import zipfile, os, shutil
jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
out = os.path.join("1", "zhfix", "jar")
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(out)
with zipfile.ZipFile(jar) as z:
    z.extractall(out)
print("extracted", out)
