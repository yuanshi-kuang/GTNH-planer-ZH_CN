# -*- coding: utf-8 -*-
import json, os
for p in [os.path.join("1","tools","translations.json"), os.path.join("1","work","localization-log.json")]:
    print("="*20,p)
    d=json.load(open(p,encoding="utf-8"))
    if "global" in d:
        print("keys", list(d.keys()), "global", len(d.get("global",{})), "scoped", sum(len(v) for v in d.get("scoped",{}).values()))
        for k,v in list(d["global"].items())[:10]: print(" ",repr(k),"=>",repr(v))
    else:
        for k in ("classes_total","classes_changed","utf8_literals_changed","translated_distinct","translation_occurrences","missing_translations"):
            v=d.get(k)
            print(k, len(v) if isinstance(v,list) else v)
        print("missing sample", d.get("missing_translations",[])[:20])
