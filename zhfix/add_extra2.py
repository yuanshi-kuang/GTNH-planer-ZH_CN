# -*- coding: utf-8 -*-
import json, os
p=os.path.join("1","zhfix","extra_map.json")
m=json.load(open(p,encoding="utf-8"))
m.update({
"Plan ":"规划 ",
" copy":" 副本",
"Leave it":"保留它",
"Leave '":"保留“",
})
json.dump(m, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=2, sort_keys=True)
print(len(m))
