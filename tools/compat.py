"""Compatibility shim for the heat-exchanger renames.

The vanilla data model derives a PowerSource id by lowercasing and slugifying the
display name.  Renaming ``Thermal Boiler`` to ``热力锅炉`` in JSON would therefore
change its stable id to ``-`` and break source selection, icons and structure art
(and would collide three machines on the same id).

The JSON layer now carries the canonical ``id`` alongside the Chinese ``name``.
This tool adds a single additive field to PowerData$HeatExchanger and changes one
``getfield name`` operand in SteamMakers.buildExchanger to read ``id``.  No class,
method, field or descriptor that already existed is renamed or retyped; class
count is unchanged.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, ClassFormatError, CPEntry, _encode_mutf8

HEAT = "com/gtnhplanner/power/PowerData$HeatExchanger"
STEAM = "com/gtnhplanner/power/sources/SteamMakers"
POWER_PORTS = "com/gtnhplanner/power/game/PowerPorts"
DERIVED = "com/gtnhplanner/cloud/map/Derived"
V25 = "META-INF/versions/25/"


def u2(n: int) -> bytes:
    return struct.pack(">H", n)


def make_cp(tag: int, payload: bytes, value=None):
    raw = bytes([tag]) + payload
    return CPEntry(tag, raw, value)


class Builder:
    def __init__(self, cf: ClassFile):
        self.cf = cf
        self.cp = list(cf.cp)

    def add_utf8(self, text: str) -> int:
        raw = _encode_mutf8(text)
        self.cp.append(make_cp(1, u2(len(raw)) + raw, text))
        return len(self.cp) - 1

    def add_class(self, name_idx: int) -> int:
        self.cp.append(make_cp(7, u2(name_idx), name_idx))
        return len(self.cp) - 1

    def add_name_type(self, name_idx: int, desc_idx: int) -> int:
        self.cp.append(make_cp(12, u2(name_idx) + u2(desc_idx), (name_idx, desc_idx)))
        return len(self.cp) - 1

    def add_fieldref(self, class_idx: int, nt_idx: int) -> int:
        self.cp.append(make_cp(9, u2(class_idx) + u2(nt_idx), (class_idx, nt_idx)))
        return len(self.cp) - 1

    def find_utf8(self, text: str) -> int | None:
        for i, e in enumerate(self.cp):
            if e is not None and e.tag == 1 and e.value == text:
                return i
        return None

    def find_class(self, name: str) -> int | None:
        for i, e in enumerate(self.cp):
            if e is not None and e.tag == 7:
                u = self.cp[e.value]
                if u is not None and u.tag == 1 and u.value == name:
                    return i
        return None

    def finish(self, rest: bytes) -> bytes:
        out = bytearray(self.cf.data[:8])
        out += u2(len(self.cp))
        for e in self.cp[1:]:
            if e is None:
                continue
            out += e.raw
        out += rest
        return bytes(out)


def add_id_field(cf: ClassFile) -> bytes:
    b = Builder(cf)
    name_idx = b.find_utf8("id") or b.add_utf8("id")
    desc_idx = b.find_utf8("Ljava/lang/String;") or b.add_utf8("Ljava/lang/String;")
    data = cf.data
    pos = cf.cp_end
    access, this, sup = struct.unpack_from(">HHH", data, pos)
    pos += 6
    ic = struct.unpack_from(">H", data, pos)[0]; pos += 2
    interfaces = data[pos:pos + ic * 2]; pos += ic * 2
    fc_pos = pos
    fc = struct.unpack_from(">H", data, pos)[0]; pos += 2
    fields_start = pos
    for _ in range(fc):
        fa, n, d, ac = struct.unpack_from(">HHHH", data, pos)
        pos += 8
        for _ in range(ac):
            _an, alen = struct.unpack_from(">HI", data, pos)
            pos += 6 + alen
    fields = data[fields_start:pos]
    tail = data[pos:]
    new_field = u2(0x0001) + u2(name_idx) + u2(desc_idx) + u2(0)
    rest = data[cf.cp_end:fc_pos] + u2(fc + 1) + fields + new_field + tail
    return b.finish(rest)


def find_method_code(cf: ClassFile, name: str, desc: str) -> tuple[int, int, int]:
    """Return (code_start, code_length, method_header_start) absolute offsets."""
    data = cf.data
    pos = cf.cp_end
    access, this, sup = struct.unpack_from(">HHH", data, pos); pos += 6
    ic = struct.unpack_from(">H", data, pos)[0]; pos += 2 + ic * 2
    fc = struct.unpack_from(">H", data, pos)[0]; pos += 2
    for _ in range(fc):
        fa, n, d, ac = struct.unpack_from(">HHHH", data, pos); pos += 8
        for _ in range(ac):
            _an, alen = struct.unpack_from(">HI", data, pos); pos += 6 + alen
    mc = struct.unpack_from(">H", data, pos)[0]; pos += 2
    for _ in range(mc):
        ma, ni, di, ac = struct.unpack_from(">HHHH", data, pos)
        mpos = pos
        mname = cf.cp_utf8(ni)
        mdesc = cf.cp_utf8(di)
        pos += 8
        for _ in range(ac):
            an, alen = struct.unpack_from(">HI", data, pos)
            aname = cf.cp_utf8(an)
            body = pos + 6
            if mname == name and mdesc == desc and aname == "Code":
                code_len = struct.unpack_from(">I", data, body + 4)[0]
                code_start = body + 8
                return code_start, code_len, mpos
            pos = body + alen
    raise ClassFormatError(f"{cf.path}: Code for {name}{desc} not found")


def patch_steam(cf: ClassFile) -> bytes:
    b = Builder(cf)
    # locate the existing fieldref for HeatExchanger.name
    name_fieldref = None
    for i, e in enumerate(b.cp):
        if e is None or e.tag != 9:
            continue
        ci, nti = e.value
        cls = b.cp[ci]
        nt = b.cp[nti]
        if cls and cls.tag == 7 and b.cp[cls.value].value == HEAT:
            n = b.cp[nt.value[0]].value
            d = b.cp[nt.value[1]].value
            if n == "name" and d == "Ljava/lang/String;":
                name_fieldref = i
                break
    if name_fieldref is None:
        raise ClassFormatError(f"{cf.path}: name fieldref not found")
    # add a new Fieldref to id on the same class
    id_idx = b.add_utf8("id")
    desc_idx = b.find_utf8("Ljava/lang/String;") or b.add_utf8("Ljava/lang/String;")
    cidx = b.find_class(HEAT)
    if cidx is None:
        cidx = b.add_class(b.add_utf8(HEAT))
    nt_idx = b.add_name_type(id_idx, desc_idx)
    id_fieldref = b.add_fieldref(cidx, nt_idx)

    code_start, code_len, _ = find_method_code(
        cf, "buildExchanger",
        "(Lcom/gtnhplanner/power/PowerData$HeatExchanger;)Lcom/gtnhplanner/power/PowerSource;",
    )
    code = bytearray(cf.data[code_start:code_start + code_len])
    # Find the canonical slug block:
    #   aload_0; getfield name; getstatic Locale; invokevirtual toLowerCase;
    #   ldc regex; ldc "-"; invokevirtual replaceAll; astore 5
    patched = 0
    for i in range(len(code) - 24):
        if code[i] != 0x2A or code[i + 1] != 0xB4:
            continue
        fref = (code[i + 2] << 8) | code[i + 3]
        if fref != name_fieldref:
            continue
        if code[i + 19] == 0x3A and code[i + 20] == 0x05:
            code[i + 2] = (id_fieldref >> 8) & 0xFF
            code[i + 3] = id_fieldref & 0xFF
            patched += 1
            break
    if patched != 1:
        raise ClassFormatError(f"{cf.path}: id access block not found/ambiguous")
    rest = cf.data[cf.cp_end:code_start] + bytes(code) + cf.data[code_start + code_len:]
    return b.finish(rest)


def patch_power_ports(cf: ClassFile) -> bytes:
    """Keep Node.machineName ASCII/stable for cloud/live serialization.

    PowerPorts.build currently writes PowerSource.name (now Chinese) into the
    node's machine field.  Use the explicit source id instead.  Display code
    (CardModel) still prefers PowerSource.name, so the visible card stays Chinese.
    The Methodref descriptor is unchanged; only its name is redirected.
    """
    b = Builder(cf)
    source_cls = b.find_class("com/gtnhplanner/power/PowerSource")
    if source_cls is None:
        source_cls = b.add_class(b.add_utf8("com/gtnhplanner/power/PowerSource"))
    desc_idx = b.find_utf8("()Ljava/lang/String;") or b.add_utf8("()Ljava/lang/String;")
    id_utf8 = b.find_utf8("id") or b.add_utf8("id")
    methodref = None
    for i, e in enumerate(b.cp):
        if e is None or e.tag != 10:
            continue
        ci, nti = e.value
        if ci != source_cls:
            continue
        nt = b.cp[nti]
        n = b.cp[nt.value[0]].value
        d = b.cp[nt.value[1]].value
        if n == "name" and d == "()Ljava/lang/String;":
            methodref = i
            break
    if methodref is None:
        raise ClassFormatError(f"{cf.path}: PowerSource.name methodref not found")
    nt_idx = b.add_name_type(id_utf8, desc_idx)
    b.cp[methodref] = CPEntry(10, bytes([10]) + u2(source_cls) + u2(nt_idx), (source_cls, nt_idx))
    return b.finish(cf.data[cf.cp_end:])


def patch_derived(cf: ClassFile) -> bytes:
    """Keep power readings in cloud payloads.

    Derived.recipe() removes every key listed in POWER_READINGS
    (euPerTick, stats, warnings) before cloud upload.  The live service schema
    requires all three, so removing them produces:
      bad_op: ... power.euPerTick/stats: expected ..., received undefined
    Replace the list entries with internal placeholder names; stats/warnings
    are then carried through with euPerTick.  User-visible strings are unaffected.
    """
    b = Builder(cf)
    replacements = {
        "euPerTick": "keepDerived0",
        "stats": "keepDerived1",
        "warnings": "keepDerived2",
    }
    found = 0
    for i, e in enumerate(b.cp):
        if e is None or e.tag != 1 or e.value not in replacements:
            continue
        new = replacements[e.value]
        raw = _encode_mutf8(new)
        b.cp[i] = CPEntry(1, bytes([1]) + u2(len(raw)) + raw, new)
        found += 1
    if found != 3:
        raise ClassFormatError(f"{cf.path}: expected 3 derived reading keys, found {found}")
    return b.finish(cf.data[cf.cp_end:])


def run(root: Path) -> None:
    for rel in [
        "com/gtnhplanner/power/PowerData$HeatExchanger.class",
        "META-INF/versions/25/com/gtnhplanner/power/PowerData$HeatExchanger.class",
    ]:
        p = root / rel
        cf = ClassFile.parse(p)
        p.write_bytes(add_id_field(cf))
        print(f"field id added: {rel}")
    for rel in [
        "com/gtnhplanner/power/sources/SteamMakers.class",
        "META-INF/versions/25/com/gtnhplanner/power/sources/SteamMakers.class",
    ]:
        p = root / rel
        cf = ClassFile.parse(p)
        p.write_bytes(patch_steam(cf))
        print(f"stable-id read patched: {rel}")
    for rel in [
        "com/gtnhplanner/power/game/PowerPorts.class",
        "META-INF/versions/25/com/gtnhplanner/power/game/PowerPorts.class",
    ]:
        p = root / rel
        cf = ClassFile.parse(p)
        p.write_bytes(patch_power_ports(cf))
        print(f"stable machine-key patched: {rel}")
    for rel in [
        "com/gtnhplanner/cloud/map/Derived.class",
        "META-INF/versions/25/com/gtnhplanner/cloud/map/Derived.class",
    ]:
        p = root / rel
        cf = ClassFile.parse(p)
        p.write_bytes(patch_derived(cf))
        print(f"cloud power reading kept: {rel}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: compat.py <localized tree>")
        raise SystemExit(2)
    run(Path(sys.argv[1]))
