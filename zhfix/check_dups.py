import zipfile, os, collections
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
c=collections.Counter(zf.namelist())
print("dups", [n for n,k in c.items() if k>1][:10])
print("helper", c.get("com/gtnhplanner/ui/card/ReasonWords.class"))
