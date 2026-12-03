# -*- coding: utf-8 -*-
import json, os, importlib.util
spec=importlib.util.spec_from_file_location("apply1", os.path.join("1","zhfix","apply1.py"))
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
src=set(mod.UI_MAP)|set(mod.EXTRA_MAP)
for t in mod.SCOPED.values(): src|=set(t)
short=sorted(s for s in src if len(s)<=14)
open(os.path.join("1","zhfix","short_sources.txt"),"w",encoding="utf-8").write("\n".join(repr(s) for s in short))
print(len(short))
