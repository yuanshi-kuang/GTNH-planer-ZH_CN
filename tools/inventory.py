import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, iter_class_files

root = Path(sys.argv[1] if len(sys.argv) > 1 else "work/orig")
out = Path(sys.argv[2] if len(sys.argv) > 2 else "work/strings.json")
records = []
classes = []
for p in iter_class_files(root):
    c = ClassFile.parse(p)
    rel = p.relative_to(root).as_posix()
    classes.append({
        "path": rel, "major": c.major, "minor": c.minor,
        "this": c.this_class_name(), "strings": len(c.string_values),
        "literal_utf8": len(c.safe_string_utf8()),
    })
    for sidx, text in c.string_values.items():
        uidx = c.cp[sidx].value
        records.append({
            "class": rel, "major": c.major, "string_index": sidx,
            "utf8_index": uidx, "text": text,
        })
out.write_text(json.dumps({"classes": classes, "strings": records}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(classes)} classes, {len(records)} string refs, {len({r['text'] for r in records})} distinct")
print(f"wrote {out}")
