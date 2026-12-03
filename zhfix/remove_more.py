# -*- coding: utf-8 -*-
import json, os
p=os.path.join("1","zhfix","ui_map.json")
m=json.load(open(p,encoding="utf-8"))
m.pop(" more", None)
json.dump(m, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=2, sort_keys=True)
print("removed", " more" not in m)
