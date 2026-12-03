"""Minimal, strict Java class-file reader/rewriter for GTNH Planner localization.

The tool intentionally knows only the class-file container and constant pool.  It
never decodes or re-emits bytecode: a rewrite changes only the payload of UTF8
constant-pool entries, leaving every CP index and every byte after the pool
byte-for-byte identical.  This makes structural compatibility mechanically
checkable.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


class ClassFormatError(ValueError):
    pass


# JVM modified UTF-8 ---------------------------------------------------------

def _decode_mutf8(raw: bytes) -> str:
    # JVM uses modified UTF-8: NUL is C0 80 and supplementary characters are
    # encoded as two CESU-8 surrogate code units.
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b & 0x80 == 0:
            if b == 0:
                raise ClassFormatError("raw NUL in MUTF-8")
            out.append(chr(b))
            i += 1
        elif b & 0xE0 == 0xC0:
            if i + 1 >= n:
                raise ClassFormatError("truncated 2-byte MUTF-8")
            b2 = raw[i + 1]
            if b2 & 0xC0 != 0x80:
                raise ClassFormatError("bad MUTF-8 continuation")
            cp = ((b & 0x1F) << 6) | (b2 & 0x3F)
            if cp == 0:
                out.append("\u0000")
            elif cp < 0x80:
                raise ClassFormatError("overlong 2-byte MUTF-8")
            else:
                out.append(chr(cp))
            i += 2
        elif b & 0xF0 == 0xE0:
            if i + 2 >= n:
                raise ClassFormatError("truncated 3-byte MUTF-8")
            b2, b3 = raw[i + 1], raw[i + 2]
            if b2 & 0xC0 != 0x80 or b3 & 0xC0 != 0x80:
                raise ClassFormatError("bad MUTF-8 continuation")
            cp = ((b & 0x0F) << 12) | ((b2 & 0x3F) << 6) | (b3 & 0x3F)
            if cp < 0x800:
                raise ClassFormatError("overlong 3-byte MUTF-8")
            if 0xD800 <= cp <= 0xDFFF:
                # Keep surrogate halves; join later if they form a pair.
                out.append(chr(cp))
            else:
                out.append(chr(cp))
            i += 3
        else:
            raise ClassFormatError(f"unsupported MUTF-8 lead byte 0x{b:02x}")
    # Join CESU-8 surrogate pairs into real code points.
    return "".join(out).encode("utf-16", "surrogatepass").decode("utf-16")


def _encode_mutf8(text: str) -> bytes:
    # Encode supplementary chars as CESU-8 surrogate pairs, NUL as C0 80.
    units = text.encode("utf-16-be", "surrogatepass")
    out = bytearray()
    for i in range(0, len(units), 2):
        cp = (units[i] << 8) | units[i + 1]
        if cp == 0:
            out += b"\xC0\x80"
        elif cp <= 0x7F:
            out.append(cp)
        elif cp <= 0x7FF:
            out.append(0xC0 | (cp >> 6))
            out.append(0x80 | (cp & 0x3F))
        else:
            out.append(0xE0 | (cp >> 12))
            out.append(0x80 | ((cp >> 6) & 0x3F))
            out.append(0x80 | (cp & 0x3F))
    return bytes(out)


# Constant pool --------------------------------------------------------------

CP_SIZES = {
    3: 4, 4: 4, 5: 8, 6: 8, 7: 2, 8: 2, 9: 4, 10: 4, 11: 4, 12: 4,
    15: 3, 16: 2, 17: 4, 18: 4, 19: 2, 20: 2,
}

TAG_NAMES = {
    1: "Utf8", 3: "Integer", 4: "Float", 5: "Long", 6: "Double",
    7: "Class", 8: "String", 9: "Fieldref", 10: "Methodref",
    11: "InterfaceMethodref", 12: "NameAndType", 15: "MethodHandle",
    16: "MethodType", 17: "Dynamic", 18: "InvokeDynamic", 19: "Module",
    20: "Package",
}


@dataclass
class CPEntry:
    tag: int
    raw: bytes
    # For Utf8, decoded value. For references, the referenced index/indices.
    value: str | int | tuple[int, ...] | None = None

    @property
    def tag_name(self) -> str:
        return TAG_NAMES.get(self.tag, f"tag{self.tag}")


@dataclass
class ClassFile:
    path: Path
    data: bytes
    major: int
    minor: int
    cp: list[CPEntry | None]
    cp_end: int
    rest: bytes
    # populated by analyse()
    utf8_users: dict[int, set[int]] = field(default_factory=dict)
    string_values: dict[int, str] = field(default_factory=dict)

    @classmethod
    def parse(cls, path: str | Path, data: bytes | None = None) -> "ClassFile":
        p = Path(path)
        if data is None:
            data = p.read_bytes()
        if len(data) < 10 or data[:4] != b"\xCA\xFE\xBA\xBE":
            raise ClassFormatError(f"{p}: bad magic")
        minor, major = struct.unpack_from(">HH", data, 4)
        if major < 45 or major > 70:
            raise ClassFormatError(f"{p}: implausible major {major}")
        pos = 8
        count = struct.unpack_from(">H", data, pos)[0]
        pos += 2
        if count < 1:
            raise ClassFormatError(f"{p}: empty constant pool")
        entries: list[CPEntry | None] = [None] * count
        idx = 1
        while idx < count:
            if pos >= len(data):
                raise ClassFormatError(f"{p}: truncated constant pool at {idx}")
            tag = data[pos]
            start = pos
            pos += 1
            if tag == 1:
                if pos + 2 > len(data):
                    raise ClassFormatError(f"{p}: truncated Utf8 length")
                ln = struct.unpack_from(">H", data, pos)[0]
                pos += 2
                raw = data[pos:pos + ln]
                if len(raw) != ln:
                    raise ClassFormatError(f"{p}: truncated Utf8 payload")
                pos += ln
                val = _decode_mutf8(raw)
                entries[idx] = CPEntry(tag, data[start:pos], val)
            elif tag in (3, 4):
                if pos + 4 > len(data):
                    raise ClassFormatError(f"{p}: truncated numeric")
                raw = data[pos:pos + 4]
                pos += 4
                entries[idx] = CPEntry(tag, data[start:pos])
            elif tag in (5, 6):
                if pos + 8 > len(data):
                    raise ClassFormatError(f"{p}: truncated long/double")
                raw = data[pos:pos + 8]
                pos += 8
                entries[idx] = CPEntry(tag, data[start:pos])
                idx += 1  # 8-byte constants consume two slots
            elif tag in (7, 8, 16, 19, 20):
                if pos + 2 > len(data):
                    raise ClassFormatError(f"{p}: truncated 2-byte cp ref")
                ref = struct.unpack_from(">H", data, pos)[0]
                raw = data[pos:pos + 2]
                pos += 2
                entries[idx] = CPEntry(tag, data[start:pos], ref)
            elif tag in (9, 10, 11, 12, 17, 18):
                if pos + 4 > len(data):
                    raise ClassFormatError(f"{p}: truncated 4-byte cp ref")
                a, b = struct.unpack_from(">HH", data, pos)
                raw = data[pos:pos + 4]
                pos += 4
                entries[idx] = CPEntry(tag, data[start:pos], (a, b))
            elif tag == 15:
                if pos + 3 > len(data):
                    raise ClassFormatError(f"{p}: truncated method handle")
                kind = data[pos]
                ref = struct.unpack_from(">H", data, pos + 1)[0]
                raw = data[pos:pos + 3]
                pos += 3
                entries[idx] = CPEntry(tag, data[start:pos], (kind, ref))
            else:
                raise ClassFormatError(f"{p}: unknown constant-pool tag {tag} at {idx}")
            idx += 1
        obj = cls(p, data, major, minor, entries, pos, data[pos:])
        obj.analyse()
        return obj

    def analyse(self) -> None:
        users: dict[int, set[int]] = {}
        strings: dict[int, str] = {}
        for i, e in enumerate(self.cp):
            if e is None:
                continue
            if e.tag in (7, 8, 16, 19, 20):
                assert isinstance(e.value, int)
                users.setdefault(e.value, set()).add(e.tag)
            elif e.tag in (9, 10, 11, 12):
                assert isinstance(e.value, tuple)
                for ref in e.value:
                    users.setdefault(ref, set()).add(e.tag)
            elif e.tag in (17, 18):
                # Dynamic/InvokeDynamic: first operand indexes BootstrapMethods,
                # not the constant pool; only the NameAndType is a CP reference.
                assert isinstance(e.value, tuple)
                users.setdefault(e.value[1], set()).add(e.tag)
            elif e.tag == 15:
                assert isinstance(e.value, tuple)
                users.setdefault(e.value[1], set()).add(e.tag)
        for i, e in enumerate(self.cp):
            if e is not None and e.tag == 8:
                assert isinstance(e.value, int)
                target = self.cp[e.value]
                if target is None or target.tag != 1 or not isinstance(target.value, str):
                    raise ClassFormatError(f"{self.path}: String #{i} does not point at Utf8")
                strings[i] = target.value
        self.utf8_users = users
        self.string_values = strings

    def structural_utf8_refs(self) -> set[int]:
        """Utf8 indices referenced by anything other than CONSTANT_String."""
        return {i for i, tags in self.utf8_users.items() if tags - {8}}

    def safe_string_utf8(self) -> dict[int, str]:
        """Utf8 entries that are string literals only and safe to rewrite."""
        out = {}
        for sidx, text in self.string_values.items():
            uidx = self.cp[sidx].value  # type: ignore[union-attr]
            assert isinstance(uidx, int)
            if self.utf8_users.get(uidx, set()) <= {8}:
                out[uidx] = text
        return out

    def cp_utf8(self, index: int) -> str:
        e = self.cp[index]
        if e is None or e.tag != 1 or not isinstance(e.value, str):
            raise ClassFormatError(f"{self.path}: cp #{index} is not Utf8")
        return e.value

    def this_class_name(self) -> str:
        idx = struct.unpack_from(">H", self.data, self.cp_end + 2)[0]
        cls = self.cp[idx]
        if cls is None or cls.tag != 7:
            raise ClassFormatError(f"{self.path}: bad this_class")
        return self.cp_utf8(cls.value)  # type: ignore[arg-type]

    def has_code(self) -> bool:
        return b"\x00\x0aCode" in self.rest

    def safe_strings(self) -> list[tuple[int, str]]:
        safe = self.safe_string_utf8()
        return sorted((u, t) for u, t in safe.items())

    def rewrite(self, changes: dict[int, str]) -> bytes:
        """Return bytes with only selected Utf8 payloads changed.

        changes maps UTF8 cp index -> replacement text.  Every changed index must
        be a literal-only Utf8 (incoming refs all tag 8).
        """
        safe = self.safe_string_utf8()
        for uidx, text in changes.items():
            if uidx not in safe:
                raise ClassFormatError(
                    f"{self.path}: refusing structural/shared Utf8 #{uidx}"
                )
            if not isinstance(text, str):
                raise TypeError("replacement must be text")
            # A Java class cannot contain a raw NUL; String constants can contain
            # U+0000, encoded as C0 80 by _encode_mutf8.
        # Rebuild the prefix through the constant pool, then splice in unchanged
        # tail.  Offsets inside the pool are not stored anywhere.
        out = bytearray(self.data[:8])
        out += struct.pack(">H", len(self.cp))
        for i in range(1, len(self.cp)):
            e = self.cp[i]
            if e is None:
                continue  # second slot of long/double
            if e.tag == 1:
                text = changes.get(i, e.value)
                assert isinstance(text, str)
                raw = _encode_mutf8(text)
                if len(raw) > 0xFFFF:
                    raise ClassFormatError(f"{self.path}: Utf8 too long")
                out.append(1)
                out += struct.pack(">H", len(raw))
                out += raw
            else:
                # e.raw always contains the tag byte plus the payload.
                out += e.raw
        out += self.rest
        return bytes(out)


def iter_class_files(root: str | Path) -> Iterable[Path]:
    return sorted(Path(root).rglob("*.class"))


def load_classes(root: str | Path) -> list[ClassFile]:
    return [ClassFile.parse(p) for p in iter_class_files(root)]


if __name__ == "__main__":
    import sys
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "work/orig")
    classes = load_classes(root)
    print(f"parsed {len(classes)} classes")
    versions: dict[int, int] = {}
    for c in classes:
        versions[c.major] = versions.get(c.major, 0) + 1
    for v, n in sorted(versions.items()):
        print(f"major {v}: {n}")
    strings = {}
    for c in classes:
        for s in c.string_values.values():
            strings[s] = strings.get(s, 0) + 1
    print(f"String constants: {sum(strings.values())} refs, {len(strings)} distinct")
    safe_u = sum(len(c.safe_string_utf8()) for c in classes)
    all_u = sum(1 for c in classes for u, t in c.safe_strings())
    print(f"literal-only Utf8: {safe_u} (all String Utf8: {all_u})")
    for s in sorted(strings):
        print(repr(s))
