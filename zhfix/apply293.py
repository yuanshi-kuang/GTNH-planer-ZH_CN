# -*- coding: utf-8 -*-
"""Adapt the zh_CN jar to GTNH 2.9.3 (GT5-Unofficial 5.09.54.279).

GT5U 5.09.54.279 removed the static methods
    gregtech.api.threads.RunnableMachineUpdate.isCurrentThreadEnabled()Z
    gregtech.api.threads.RunnableMachineUpdate.setCurrentThreadEnabled(Z)V
and moved them to GTMod.proxy.getRunnableUpdateManager().

The planner calls the old static methods from MultiblockRenderer (root and
META-INF/versions/25).  Instead of touching bytecode offsets we redirect those
two CONSTANT_Methodref entries to com/gtnhplanner/compat/MachineUpdates, a small
bridge class that prefers the new manager API and falls back to the legacy
static methods on GTNH 2.9.0-2.9.2.

Usage (from the repository root):
    python zhfix/apply293.py [input.jar] [output.jar]
"""
from __future__ import annotations

import hashlib
import struct
import sys
import zipfile
from pathlib import Path

ZHIX = Path(__file__).resolve().parent
ROOT = ZHIX.parent
sys.path.insert(0, str(ROOT / "tools"))
from classfile import ClassFile, _encode_mutf8  # noqa: E402

OLD_OWNER = "gregtech/api/threads/RunnableMachineUpdate"
NEW_OWNER = "com/gtnhplanner/compat/MachineUpdates"
HELPER_PATH = "com/gtnhplanner/compat/MachineUpdates.class"
TARGET_METHODS = {
    ("isCurrentThreadEnabled", "()Z"),
    ("setCurrentThreadEnabled", "(Z)V"),
}
TARGET_CLASSES = (
    "com/gtnhplanner/ui/gt/MultiblockRenderer.class",
    "META-INF/versions/25/com/gtnhplanner/ui/gt/MultiblockRenderer.class",
)
DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out293.jar"
HELPER_CLASS = ZHIX / "classes" / Path(HELPER_PATH)


def patch_class(name: str, data: bytes) -> tuple[bytes, int]:
    cf = ClassFile.parse(name, data)
    cp = cf.cp
    hits = []
    for i, e in enumerate(cp):
        if e is None or e.tag != 10:
            continue
        ci, nti = e.value
        owner = cf.cp_utf8(cp[ci].value)
        nt = cp[nti]
        nm, ds = cf.cp_utf8(nt.value[0]), cf.cp_utf8(nt.value[1])
        if owner == OLD_OWNER and (nm, ds) in TARGET_METHODS:
            hits.append((i, nm, ds, ci))
    if not hits:
        raise SystemExit(f"{name}: no references to {OLD_OWNER} found (already patched?)")
    for method in TARGET_METHODS:
        found = [h for h in hits if (h[1], h[2]) == method]
        if len(found) != 1:
            raise SystemExit(f"{name}: expected exactly one ref to {method}, found {len(found)}")

    # Append Utf8 + Class entries for the bridge owner.
    utf8_raw = _encode_mutf8(NEW_OWNER)
    new_utf8 = len(cp)
    new_class = new_utf8 + 1
    new_count = len(cp) + 2
    extra = [
        b"\x01" + struct.pack(">H", len(utf8_raw)) + utf8_raw,
        b"\x07" + struct.pack(">H", new_utf8),
    ]

    # Rewrite the matching Methodref class_index to the new Class entry.
    replaced = {}
    for i, nm, ds, ci in hits:
        nat = cp[i].value[1]
        replaced[i] = b"\x0a" + struct.pack(">HH", new_class, nat)

    out = bytearray(cf.data[:4])
    out += struct.pack(">HH", cf.minor, cf.major)
    out += struct.pack(">H", new_count)
    for i in range(1, len(cp)):
        if i in replaced:
            out += replaced[i]
        elif cp[i] is not None:
            out += cp[i].raw
    for raw in extra:
        out += raw
    out += cf.rest

    # Self-check: the patched class parses and its refs point at the bridge.
    check = ClassFile.parse(name, bytes(out))
    seen = set()
    for e in check.cp:
        if e is not None and e.tag == 10:
            cidx, ntidx = e.value
            owner = check.cp_utf8(check.cp[cidx].value)
            nt = check.cp[ntidx]
            key = (owner, check.cp_utf8(nt.value[0]), check.cp_utf8(nt.value[1]))
            if key in {(NEW_OWNER, m, d) for m, d in TARGET_METHODS}:
                seen.add((key[1], key[2]))
    if seen != TARGET_METHODS:
        raise SystemExit(f"{name}: patch self-check failed, got {seen}")
    return bytes(out), len(hits)


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    if not HELPER_CLASS.exists():
        raise SystemExit(
            f"missing {HELPER_CLASS}\ncompile it first:\n"
            f"  javac --release 8 -encoding UTF-8 -d zhfix/classes "
            f"zhfix/src/com/gtnhplanner/compat/MachineUpdates.java"
        )

    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}

    if HELPER_PATH in data:
        raise SystemExit("input jar already contains the 2.9.3 bridge class")
    total = 0
    for name in TARGET_CLASSES:
        patched, n = patch_class(name, data[name])
        data[name] = patched
        total += n
        print(f"patched {name}: {n} method refs -> {NEW_OWNER}")

    helper = HELPER_CLASS.read_bytes()
    ClassFile.parse(HELPER_PATH, helper)  # must be a valid class file (Java 8)
    data[HELPER_PATH] = helper
    anchor = "com/gtnhplanner/ui/card/ReasonWords.class"
    pos = order.index(anchor) + 1 if anchor in order else len(order)
    order.insert(pos, HELPER_PATH)

    outp.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(outp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        for name in order:
            src = infos.get(name)
            if src is not None:
                info = zipfile.ZipInfo(name, date_time=src.date_time)
                info.external_attr = src.external_attr
                info.create_system = src.create_system
            else:
                info = zipfile.ZipInfo(name, date_time=(2026, 12, 25, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.create_system = 0
            info.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(info, data[name])

    digest = hashlib.sha256(outp.read_bytes()).hexdigest()
    print(f"method refs redirected: {total}")
    print(f"wrote {outp} ({outp.stat().st_size} bytes)")
    print(f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
