"""Pack the localized tree into the multi-release jar, manifest first."""
from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: pack.py <tree> <original.jar> <output.jar>")
        return 2
    tree, original, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    orig = zipfile.ZipFile(original)
    infos = {i.filename: i for i in orig.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in orig.infolist() if not i.filename.endswith("/")]
    files = {p.relative_to(tree).as_posix(): p for p in tree.rglob("*") if p.is_file()}
    if set(files) != set(order):
        print("entry set differs from original")
        print("only original", sorted(set(order) - set(files))[:10])
        print("only tree", sorted(set(files) - set(order))[:10])
        return 1
    order.remove("META-INF/MANIFEST.MF")
    order.insert(0, "META-INF/MANIFEST.MF")
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in order:
            src_info = infos[name]
            info = zipfile.ZipInfo(name, date_time=src_info.date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = src_info.external_attr
            info.create_system = src_info.create_system
            z.writestr(info, files[name].read_bytes())
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    print(f"sha256 {h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
