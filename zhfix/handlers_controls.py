# -*- coding: utf-8 -*-
import zipfile, os, json, re
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
d=json.loads(zf.read("assets/gtnhplanner/machines/handlers.json").decode("utf-8"))
ctrl=d.get("controls",{})
print("controls",len(ctrl))
for k,v in list(ctrl.items())[:40]:
    print(k, v.get("label"), [t.get("label") for t in v.get("tiers",[])][:4])
