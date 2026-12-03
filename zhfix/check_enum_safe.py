# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.path.insert(0, os.path.join("1","tools"))
from classfile import ClassFile
jar = os.path.join("1","gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
for n in ["com/gtnhplanner/data/flowchart/balancer/UpToReason.class","com/gtnhplanner/ui/card/CardFace$Tone.class"]:
    cf=ClassFile.parse(n, zf.read(n))
    print("="*20,n)
    safe = dict(cf.safe_strings())
    for t in ["FULL","BOTTLENECK","STARVED","CLOGGED","UNUSED","LIMITED","FORCED","PLAIN"]:
        # find indices of this literal
        idxs=[u for u,s in safe.items() if s==t]
        print(t, "safe idx", idxs)
