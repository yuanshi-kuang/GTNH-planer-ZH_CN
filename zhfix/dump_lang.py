# -*- coding: utf-8 -*-
import zipfile, os
jar = os.path.join("1", "gtnhplanner-0.2.0-beta.3-zh_CN.jar")
zf = zipfile.ZipFile(jar)
for name in ["assets/gtnhplanner/lang/en_US.lang", "assets/gtnhplanner/lang/zh_CN.lang"]:
    raw = zf.read(name)
    print("="*30, name, len(raw))
    try:
        text = raw.decode("utf-8")
    except Exception as e:
        text = raw.decode("utf-8", "replace")
    print(text[:4000])
