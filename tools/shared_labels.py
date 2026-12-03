"""Translate display-only labels that share a UTF8 with a method/field name.

`Working.discount` and `Working.recipes` are both a formula-row label and a
method reference/method name.  Renaming the shared UTF8 would rename a method or
break the Heat.discount call.  This tool instead:

  * keeps the original UTF8 (method/field spelling) untouched;
  * appends a new UTF8 containing the Chinese display text;
  * repoints only the CONSTANT_String entry at the new UTF8.

The class/method/field names, descriptors, bytecode and structural UTF8s stay
unchanged.  Only a display String constant is redirected.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, CPEntry, _encode_mutf8

SPECS = {
    "com/gtnhplanner/machines/web/Working.class": [
        ("discount", "折扣"),
        ("recipes", "配方"),
        ("heat", "热量"),
        ("amps", "A"),
        ("tier", "等级"),
    ],
    "META-INF/versions/25/com/gtnhplanner/machines/web/Working.class": [
        ("discount", "折扣"),
        ("recipes", "配方"),
        ("heat", "热量"),
        ("amps", "A"),
        ("tier", "等级"),
    ],
    "META-INF/versions/25/com/gtnhplanner/nei/PlanMenu.class": [
        ("current", "当前"),
    ],
}


def u2(n: int) -> bytes:
    return struct.pack(">H", n)


def add_utf8(cf: ClassFile, text: str) -> int:
    raw = _encode_mutf8(text)
    cf.cp.append(CPEntry(1, b"\x01" + u2(len(raw)) + raw, text))
    return len(cf.cp) - 1


def serialize(cf: ClassFile) -> bytes:
    out = bytearray(cf.data[:8])
    out += u2(len(cf.cp))
    for e in cf.cp[1:]:
        if e is not None:
            out += e.raw
    out += cf.rest
    return bytes(out)


def apply(root: Path, rel: str, specs: list[tuple[str, str]]) -> None:
    p = root / rel
    cf = ClassFile.parse(p)
    for source, target in specs:
        uidx = None
        for i, e in enumerate(cf.cp):
            if e is not None and e.tag == 1 and e.value == source:
                uidx = i
                break
        if uidx is None:
            raise ValueError(f"{rel}: missing Utf8 {source!r}")
        string_refs = [
            i for i, e in enumerate(cf.cp)
            if e is not None and e.tag == 8 and e.value == uidx
        ]
        if not string_refs:
            raise ValueError(f"{rel}: {source!r} has no display String")
        new_utf8 = add_utf8(cf, target)
        for si in string_refs:
            cf.cp[si] = CPEntry(8, b"\x08" + u2(new_utf8), new_utf8)
        print(f"{rel}: display {source!r} -> {target!r} "
              f"({len(string_refs)} String constant(s); structural spelling retained)")
    p.write_bytes(serialize(cf))


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: shared_labels.py <localized tree>")
        return 2
    root = Path(sys.argv[1])
    for rel, specs in SPECS.items():
        apply(root, rel, specs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
