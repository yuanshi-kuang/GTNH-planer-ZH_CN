import zipfile, os, json
zf=zipfile.ZipFile(os.path.join("1","zhfix","out.jar"))
d=json.loads(zf.read("mcmod.info").decode("utf-8"))
open(os.path.join("1","zhfix","mcmod.txt"),"w",encoding="utf-8").write(d["modList"][0]["name"]+"\n"+d["modList"][0]["description"]+"\n"+d["modList"][0]["credits"])
