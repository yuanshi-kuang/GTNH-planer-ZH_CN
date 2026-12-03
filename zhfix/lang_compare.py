# -*- coding: utf-8 -*-
import zipfile, os, re, json
jar=os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf=zipfile.ZipFile(jar)
def parse(name):
    raw=zf.read(name)
    txt=raw.decode("utf-8-sig","replace")
    d={}
    for line in txt.splitlines():
        if not line.strip() or line.lstrip().startswith("#"): continue
        if "=" in line:
            k,v=line.split("=",1); d[k]=v
    return d
en=parse("assets/gtnhplanner/lang/en_US.lang"); zh=parse("assets/gtnhplanner/lang/zh_CN.lang")
print("en keys",len(en),"zh keys",len(zh))
print("missing in zh",len(set(en)-set(zh)), list(set(en)-set(zh))[:20])
print("extra in zh",len(set(zh)-set(en)), list(set(zh)-set(en))[:20])
cjk=re.compile(r'[\u4e00-\u9fff]')
eng=[(k,v) for k,v in en.items() if re.search(r'[A-Za-z]',v) and not cjk.search(v)]
print("en english values",len(eng))
for k,v in eng[:80]: print(k,"=",v)
