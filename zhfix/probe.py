# -*- coding: utf-8 -*-
import zipfile, os, sys
jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
names = zf.namelist()
print("entries", len(names))
print("lang entries:")
for n in names:
    if "/lang/" in n:
        print(" ", n)
print("json entries (assets/gtnhplanner):")
for n in names:
    if n.startswith("assets/gtnhplanner/") and n.endswith(".json"):
        print(" ", n, zf.getinfo(n).file_size)
terms = [b"has nowhere to go", b"Placed", b"Open the planner", b"Labels:", b"CLOGGED", b"nowhere", b"planner to"]
for t in terms:
    hits = []
    for n in names:
        if n.endswith((".class", ".json", ".txt", ".info", ".cfg")):
            data = zf.read(n)
            if t in data:
                hits.append(n)
    print(t.decode(), len(hits), hits[:20])
