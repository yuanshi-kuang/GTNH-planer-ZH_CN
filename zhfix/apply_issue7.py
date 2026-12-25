# -*- coding: utf-8 -*-
"""Fix issue #7: wildcard metadata 32767 (minecraft:glass@32767) does not match normal items.

RecipePropertyAPI registers the ITEM ResourceProperty with:
  * connectionChecker = itemsMatch(ItemStack, ItemStack)        (canConnect / link ports)
  * sameChecker       = lambda$static$2(ItemStack, ItemStack)   (Port.same / deduplicate)
  * hashCodeExtractor = lambda$static$3(ItemStack)              (Summary ResourceKey hash)

The original implementations compare item + damage literally, so a GT recipe input stack
with OreDictionary.WILDCARD_VALUE (32767) never matches the normal meta-0 output stack.
com.gtnhplanner.compat.SafeItems provides wildcard-aware replacements; this script repoints
the three CONSTANT_MethodHandle entries (used by LambdaMetafactory in the static initializer)
to SafeItems.match / SafeItems.same / SafeItems.hash.

Only those MethodHandle reference indices change; no bytecode or method descriptors change.
The root and META-INF/versions/25 variants of RecipePropertyAPI are both patched.

Usage (from the repository root):
    python zhfix/apply_issue7.py [input.jar] [output.jar]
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
from classfile import ClassFile  # noqa: E402

TARGET_OWNER = "com/gtnhplanner/api/RecipePropertyAPI"
HELPER_OWNER = "com/gtnhplanner/compat/SafeItems"
TARGET_CLASSES = (
    "com/gtnhplanner/api/RecipePropertyAPI.class",
    "META-INF/versions/25/com/gtnhplanner/api/RecipePropertyAPI.class",
)
HELPER_PATH = "com/gtnhplanner/compat/SafeItems.class"
HELPER_CLASS = ZHIX / "classes" / Path(HELPER_PATH)
DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out_issue7.jar"

ITEM_ITEM = "(Lnet/minecraft/item/ItemStack;Lnet/minecraft/item/ItemStack;)Z"
ITEM_INT = "(Lnet/minecraft/item/ItemStack;)I"
RULES = {
    "itemsMatch": ("match", ITEM_ITEM),
    "lambda$static$2": ("same", ITEM_ITEM),
    "lambda$static$3": ("hash", ITEM_INT),
}


class PoolEditor:
    def __init__(self, cf: ClassFile):
        self.cf = cf
        self.start = len(cf.cp)
        self.raw: list[bytes] = []

    def _add(self, raw: bytes) -> int:
        idx = self.start + len(self.raw)
        self.raw.append(raw)
        return idx

    def utf8(self, text: str) -> int:
        b = text.encode("utf-8")
        return self._add(b"\x01" + struct.pack(">H", len(b)) + b)

    def cls(self, name: str) -> int:
        return self._add(b"\x07" + struct.pack(">H", self.utf8(name)))

    def nat(self, name: str, desc: str) -> int:
        return self._add(b"\x0c" + struct.pack(">HH", self.utf8(name), self.utf8(desc)))

    def methodref(self, cls_idx: int, nat_idx: int) -> int:
        return self._add(b"\x0a" + struct.pack(">HH", cls_idx, nat_idx))


def patch_class(name: str, data: bytes) -> tuple[bytes, list[str]]:
    cf = ClassFile.parse(name, data)
    cp = cf.cp
    replaced: dict[int, bytes] = {}
    hits: list[str] = []
    needed: dict[str, tuple[str, str]] = {}

    for i, e in enumerate(cp):
        if e is None or e.tag != 15:
            continue
        kind = e.raw[1]
        ref_idx = struct.unpack_from(">H", e.raw, 2)[0]
        ref = cp[ref_idx]
        if ref is None or ref.tag != 10:
            continue
        ci, nti = ref.value
        owner = cf.cp_utf8(cp[ci].value)
        nt = cp[nti]
        mname, mdesc = cf.cp_utf8(nt.value[0]), cf.cp_utf8(nt.value[1])
        if owner == TARGET_OWNER and mname in RULES:
            new_name, expected_desc = RULES[mname]
            if mdesc != expected_desc:
                raise SystemExit(f"{name}: unexpected descriptor for {mname}: {mdesc}")
            needed[mname] = (new_name, mdesc)
            replaced[i] = (kind, ref_idx, mname)
            hits.append(f"MethodHandle#{i} {mname}{mdesc} -> {HELPER_OWNER}.{new_name}")

    if not hits:
        return data, []

    pool = PoolEditor(cf)
    helper_cls = pool.cls(HELPER_OWNER)
    new_refs: dict[str, int] = {}
    for old_name, (new_name, desc) in needed.items():
        new_refs[old_name] = pool.methodref(helper_cls, pool.nat(new_name, desc))

    final_replaced: dict[int, bytes] = {}
    for mh_idx, (kind, _old_ref, old_name) in replaced.items():
        final_replaced[mh_idx] = b"\x0f" + bytes([kind]) + struct.pack(">H", new_refs[old_name])

    out = bytearray(cf.data[:4])
    out += struct.pack(">HH", cf.minor, cf.major)
    out += struct.pack(">H", len(cp) + len(pool.raw))
    for i in range(1, len(cp)):
        if i in final_replaced:
            out += final_replaced[i]
        elif cp[i] is not None:
            out += cp[i].raw
    for raw in pool.raw:
        out += raw
    out += cf.rest

    check = ClassFile.parse(name, bytes(out))
    helper_methods = set()
    for e in check.cp:
        if e is None or e.tag != 15:
            continue
        ref_idx = struct.unpack_from(">H", e.raw, 2)[0]
        ref = check.cp[ref_idx]
        if ref is None or ref.tag != 10:
            continue
        ci, nti = ref.value
        if check.cp_utf8(check.cp[ci].value) == HELPER_OWNER:
            nt = check.cp[nti]
            helper_methods.add(check.cp_utf8(nt.value[0]))
    if helper_methods != {v[0] for v in needed.values()}:
        raise SystemExit(f"{name}: self-check failed, helper methods = {helper_methods}")
    if len(hits) != len(RULES):
        raise SystemExit(f"{name}: expected {len(RULES)} handle hits, got {len(hits)}: {hits}")
    return bytes(out), hits


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    if not HELPER_CLASS.exists():
        raise SystemExit(
            f"missing {HELPER_CLASS}\ncompile SafeItems first (see V1.3-修复记录.md)"
        )
    helper = HELPER_CLASS.read_bytes()
    cf = ClassFile.parse(HELPER_PATH, helper)
    if cf.major != 52:
        raise SystemExit(f"SafeItems.class must be Java 8 (major 52), got {cf.major}")

    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}
    if HELPER_PATH in data:
        raise SystemExit("input jar already contains SafeItems.class")

    for name in TARGET_CLASSES:
        patched, hits = patch_class(name, data[name])
        data[name] = patched
        for h in hits:
            print(f"{name}: {h}")

    data[HELPER_PATH] = helper
    anchor = "com/gtnhplanner/compat/SafeTargetRecipe.class"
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
    print(f"wrote {outp} ({outp.stat().st_size} bytes)")
    print(f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
