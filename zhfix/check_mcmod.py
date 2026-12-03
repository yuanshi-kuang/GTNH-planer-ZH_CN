# -*- coding: utf-8 -*-
import zipfile, os, json
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
d=json.loads(zf.read("mcmod.info").decode("utf-8"))
print(d["modList"][0]["name"])
print(d["modList"][0]["description"])
print(d["modList"][0]["credits"])
