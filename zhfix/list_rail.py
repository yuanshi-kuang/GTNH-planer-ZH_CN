import zipfile, os
zf=zipfile.ZipFile(os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar"))
for n in zf.namelist():
    if "OverviewRail" in n or "CardFace" in n or "ReasonWords" in n:
        print(n)
