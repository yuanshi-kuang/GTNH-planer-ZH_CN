# -*- coding: utf-8 -*-
import zipfile, os, json
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
for n in zf.namelist():
    if n.endswith("mcmod.info"):
        print(n)
        print(zf.read(n).decode("utf-8","replace")[:2000])
