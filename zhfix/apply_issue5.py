# -*- coding: utf-8 -*-
"""Fix issue #5: NullPointerException in GTProvider.extractGTRecipe (GTNH 2.9.x).

GT recipes may contain null entries in mInputs / mOutputs / mFluidInputs /
mFluidOutputs.  The old code:
  * read mInputs[i].stackSize directly            -> NPE on null input
  * read mFluidInputs[i].amount directly          -> NPE on null fluid input
  * added a Port built from copyOf(null) = null   -> null-valued outputs

The patch keeps every bytecode offset, line table and stack map frame intact:
  * GETFIELD ItemStack.field_77994_a:I  -> INVOKESTATIC SafeRecipe.itemCount(ItemStack)I
  * GETFIELD FluidStack.amount:I        -> INVOKESTATIC SafeRecipe.fluidAmount(FluidStack)I
  * INVOKEINTERFACE List.add(Object)Z   -> INVOKESTATIC SafeRecipe.addPort(List,Object)Z
    (padded with two NOPs; same 5-byte instruction width)
SafeRecipe is a tiny bridge class packed at the jar root and shared by the root
and META-INF/versions/25 variants of GTProvider.

Usage (from the repository root):
    python zhfix/apply_issue5.py [input.jar] [output.jar]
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

TARGET_METHOD_NAME = "extractGTRecipe"
TARGET_METHOD_DESC = (
    "(Lcom/gtnhplanner/data/flowchart/Node;Lcodechicken/nei/recipe/IRecipeHandler;I)"
    "Ljava/util/Map;"
)
TARGET_CLASSES = (
    "com/gtnhplanner/data/provider/GTProvider.class",
    "META-INF/versions/25/com/gtnhplanner/data/provider/GTProvider.class",
)
HELPER_PATH = "com/gtnhplanner/compat/SafeRecipe.class"
HELPER_CLASS = ZHIX / "classes" / Path(HELPER_PATH)
DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out_issue5.jar"

ITEM_FIELD = ("net/minecraft/item/ItemStack", "field_77994_a", "I")
FLUID_FIELD = ("net/minecraftforge/fluids/FluidStack", "amount", "I")
LIST_ADD = ("java/util/List", "add", "(Ljava/lang/Object;)Z")


class PoolEditor:
    """Append new constant-pool entries while keeping old indices untouched."""

    def __init__(self, cf: ClassFile):
        self.cf = cf
        self.start = len(cf.cp)  # next valid index = old constant_pool_count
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


def find_fieldref(cf: ClassFile, owner: str, name: str, desc: str) -> int:
    found = []
    for i, e in enumerate(cf.cp):
        if e is None or e.tag != 9:
            continue
        ci, nti = e.value
        if cf.cp_utf8(cf.cp[ci].value) != owner:
            continue
        nt = cf.cp[nti]
        if cf.cp_utf8(nt.value[0]) == name and cf.cp_utf8(nt.value[1]) == desc:
            found.append(i)
    if len(found) != 1:
        raise SystemExit(f"{cf.path}: expected one field ref {owner}.{name}:{desc}, got {found}")
    return found[0]


def find_interface_methodref(cf: ClassFile, owner: str, name: str, desc: str) -> int:
    found = []
    for i, e in enumerate(cf.cp):
        if e is None or e.tag != 11:
            continue
        ci, nti = e.value
        if cf.cp_utf8(cf.cp[ci].value) != owner:
            continue
        nt = cf.cp[nti]
        if cf.cp_utf8(nt.value[0]) == name and cf.cp_utf8(nt.value[1]) == desc:
            found.append(i)
    if len(found) != 1:
        raise SystemExit(f"{cf.path}: expected one interface ref {owner}.{name}{desc}, got {found}")
    return found[0]


def patch_method_rest(
    cf: ClassFile,
    item_ref: int,
    fluid_ref: int,
    add_ref: int,
) -> tuple[bytes, dict[str, int]]:
    """Patch code bytes inside extractGTRecipe; offsets stay identical."""
    rest = bytearray(cf.rest)
    pos = 6  # access_flags, this_class, super_class
    intf_count = struct.unpack_from(">H", rest, pos)[0]
    pos += 2 + 2 * intf_count

    def skip_members(p: int) -> int:
        count = struct.unpack_from(">H", rest, p)[0]
        p += 2
        for _ in range(count):
            _acc, _ni, _di, ac = struct.unpack_from(">HHHH", rest, p)
            p += 8
            for _ in range(ac):
                _an, al = struct.unpack_from(">HI", rest, p)
                p += 6 + al
        return p

    pos = skip_members(pos)  # fields
    method_count = struct.unpack_from(">H", rest, pos)[0]
    pos += 2
    code_off = code_len = None
    for _ in range(method_count):
        acc, ni, di, ac = struct.unpack_from(">HHHH", rest, pos)
        pos += 8
        mname, mdesc = cf.cp_utf8(ni), cf.cp_utf8(di)
        for _ in range(ac):
            an, al = struct.unpack_from(">HI", rest, pos)
            info = pos + 6
            if mname == TARGET_METHOD_NAME and mdesc == TARGET_METHOD_DESC and cf.cp_utf8(an) == "Code":
                _ms, _ml, clen = struct.unpack_from(">HHI", rest, info)
                if code_off is not None:
                    raise SystemExit(f"{cf.path}: duplicate Code attribute in target method")
                code_off, code_len = info + 8, clen
            pos = info + al
    if code_off is None:
        raise SystemExit(f"{cf.path}: target method not found")

    code = bytearray(rest[code_off:code_off + code_len])

    def replace(old: bytes, new: bytes, expected: int, label: str) -> int:
        if len(old) != len(new):
            raise SystemExit(f"{label}: replacement length differs")
        hits = []
        s = 0
        while True:
            i = code.find(old, s)
            if i < 0:
                break
            hits.append(i)
            s = i + 1
        if len(hits) != expected:
            raise SystemExit(
                f"{cf.path}: {label}: expected {expected} occurrence(s), found {len(hits)} at {hits}"
            )
        for i in hits:
            code[i:i + len(old)] = new
        return len(hits)

    item_field = find_fieldref(cf, *ITEM_FIELD)
    fluid_field = find_fieldref(cf, *FLUID_FIELD)
    list_add = find_interface_methodref(cf, *LIST_ADD)

    n_item = replace(
        b"\xb4" + struct.pack(">H", item_field),
        b"\xb8" + struct.pack(">H", item_ref),
        1,
        "GETFIELD ItemStack.field_77994_a",
    )
    n_fluid = replace(
        b"\xb4" + struct.pack(">H", fluid_field),
        b"\xb8" + struct.pack(">H", fluid_ref),
        1,
        "GETFIELD FluidStack.amount",
    )
    # invokeinterface is 5 bytes: opcode, index(2), count=2, 0; invokestatic is 3 bytes + 2 NOPs.
    n_add = replace(
        b"\xb9" + struct.pack(">H", list_add) + b"\x02\x00",
        b"\xb8" + struct.pack(">H", add_ref) + b"\x00\x00",
        4,
        "INVOKEINTERFACE List.add",
    )
    rest[code_off:code_off + code_len] = code
    return bytes(rest), {"item": n_item, "fluid": n_fluid, "add": n_add}


def patch_class(name: str, data: bytes) -> tuple[bytes, dict[str, int]]:
    cf = ClassFile.parse(name, data)
    pool = PoolEditor(cf)
    helper_cls = pool.cls("com/gtnhplanner/compat/SafeRecipe")
    item_ref = pool.methodref(helper_cls, pool.nat("itemCount", "(Lnet/minecraft/item/ItemStack;)I"))
    fluid_ref = pool.methodref(helper_cls, pool.nat("fluidAmount", "(Lnet/minecraftforge/fluids/FluidStack;)I"))
    add_ref = pool.methodref(helper_cls, pool.nat("addPort", "(Ljava/util/List;Ljava/lang/Object;)Z"))

    new_rest, counts = patch_method_rest(cf, item_ref, fluid_ref, add_ref)

    out = bytearray(cf.data[:4])
    out += struct.pack(">HH", cf.minor, cf.major)
    out += struct.pack(">H", len(cf.cp) + len(pool.raw))
    for i in range(1, len(cf.cp)):
        if cf.cp[i] is not None:
            out += cf.cp[i].raw
    for raw in pool.raw:
        out += raw
    out += new_rest

    # Self-check: parse the patched class and confirm the three new refs exist.
    check = ClassFile.parse(name, bytes(out))
    owners = set()
    for e in check.cp:
        if e is not None and e.tag == 10:
            ci, nti = e.value
            if check.cp_utf8(check.cp[ci].value) == "com/gtnhplanner/compat/SafeRecipe":
                nt = check.cp[nti]
                owners.add((check.cp_utf8(nt.value[0]), check.cp_utf8(nt.value[1])))
    expected = {
        ("itemCount", "(Lnet/minecraft/item/ItemStack;)I"),
        ("fluidAmount", "(Lnet/minecraftforge/fluids/FluidStack;)I"),
        ("addPort", "(Ljava/util/List;Ljava/lang/Object;)Z"),
    }
    if owners != expected:
        raise SystemExit(f"{name}: self-check failed, helper refs = {owners}")
    return bytes(out), counts


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    if not HELPER_CLASS.exists():
        raise SystemExit(
            f"missing {HELPER_CLASS}\ncompile it first:\n"
            "  javac --release 8 -encoding UTF-8 -cp gtnhplanner-0.2.0-beta.3-zh_CN.jar "
            "-sourcepath zhfix/stubs -d zhfix/classes "
            "zhfix/stubs/net/minecraft/item/ItemStack.java "
            "zhfix/stubs/net/minecraftforge/fluids/FluidStack.java "
            "zhfix/src/com/gtnhplanner/compat/SafeRecipe.java"
        )

    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}
    if HELPER_PATH in data:
        raise SystemExit("input jar already contains SafeRecipe.class")

    helper = HELPER_CLASS.read_bytes()
    helper_cf = ClassFile.parse(HELPER_PATH, helper)
    if helper_cf.major != 52:
        raise SystemExit(f"SafeRecipe.class must be Java 8 (major 52), got {helper_cf.major}")
    data[HELPER_PATH] = helper

    for name in TARGET_CLASSES:
        patched, counts = patch_class(name, data[name])
        data[name] = patched
        print(f"patched {name}: {counts}")

    anchor = "com/gtnhplanner/compat/MachineUpdates.class"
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
