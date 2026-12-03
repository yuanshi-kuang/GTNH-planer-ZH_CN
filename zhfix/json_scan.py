# -*- coding: utf-8 -*-
import zipfile, os, json, re
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
cjk=re.compile(r'[\u4e00-\u9fff]'); eng=re.compile(r'[A-Za-z]')
for n in ["assets/gtnhplanner/machines/handlers.json","assets/gtnhplanner/power/power-planner-data.json","assets/gtnhplanner/machines/fusion-startups.json","assets/gtnhplanner/tutorial/starts.json"]:
    d=json.loads(zf.read(n).decode("utf-8"))
    vals=[]
    def walk(o,path=""):
        if isinstance(o,dict):
            for k,v in o.items():
                if k in ("name","label","title","description","text") and isinstance(v,str) and eng.search(v) and not cjk.search(v):
                    vals.append((path+"/"+k,v))
                walk(v,path+"/"+str(k))
        elif isinstance(o,list):
            for i,v in enumerate(o): walk(v,path+"/"+str(i))
    walk(d)
    print(n, "english name/label/title/desc", len(vals))
    for p,v in vals[:15]: print("  ",p,repr(v)[:160])
