# -*- coding: utf-8 -*-
"""Fix issue #1: InlineNumber numeric editor ignores NumPad keys.

InlineNumber.keyPressed(char, int) accepted only allowed(typedChar). On GTNH
(where Keyboard event characters for NumPad often aren't printable) pressing
NumPad digits / decimal / operators did nothing.

The tail of keyPressed (19 bytes at offset 364, identical in root and MRJ25
variants) is replaced in place with the same length bytecode:
    ... default branch (after Ctrl+V handling):
    if (ctrl) return;                       // iload_3; ifne +18
    insert(SafeInput.valueOf(typed, key));  // aload_0; iload_1; iload_2; invokestatic; invokevirtual
    // 6 NOP padding to keep the exact 19-byte width
SafeInput keeps allowed typed chars (normal keyboard) and maps NumPad key codes
(LWJGL2 181-190/220/111/106/109/107 and GLFW 320-334 fallback) to the same chars.

No branch targets, stack map frames, exception tables or offsets change.

Usage (from the repository root):
    python zhfix/apply_issue1.py [input.jar] [output.jar]
"""
from __future__ import annotations

import hashlib
import re
import struct
import sys
import zipfile
from pathlib import Path

ZHIX = Path(__file__).resolve().parent
ROOT = ZHIX.parent
sys.path.insert(0, str(ROOT / "tools"))
from classfile import ClassFile  # noqa: E402

HELPER_OWNER = "com/gtnhplanner/compat/SafeInput"
HELPER_PATH = "com/gtnhplanner/compat/SafeInput.class"
HELPER_CLASS = ZHIX / "classes" / Path(HELPER_PATH)
TARGET_CLASSES = (
    "com/gtnhplanner/ui/popup/InlineNumber.class",
    "META-INF/versions/25/com/gtnhplanner/ui/popup/InlineNumber.class",
)
DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out_issue1.jar"

# iload_3; ifne +18; iload_1; invokestatic allowed(C)Z; ifeq +11;
# aload_0; iload_1; invokestatic String.valueOf(C); invokevirtual insert(String)V
TAIL_PATTERN = re.compile(
    rb"\x1d\x9a(..)\x1b\xb8(..)\x99(..)\x2a\x1b\xb8(..)\xb6(..)"
)
# Sanity: the matched original sequence has opcode bytes in this exact layout.
EXPECTED_LEN = 19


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


def patch_class(name: str, data: bytes) -> tuple[bytes, int]:
    cf = ClassFile.parse(name, data)
    pool = PoolEditor(cf)
    helper_cls = pool.cls(HELPER_OWNER)
    helper_ref = pool.methodref(helper_cls, pool.nat("valueOf", "(CI)Ljava/lang/String;"))

    rest = bytearray(cf.rest)
    pos = 6
    intf = struct.unpack_from(">H", rest, pos)[0]
    pos += 2 + 2 * intf

    def skip_members(p: int) -> int:
        count = struct.unpack_from(">H", rest, p)[0]
        p += 2
        for _ in range(count):
            _a, _n, _d, ac = struct.unpack_from(">HHHH", rest, p)
            p += 8
            for _ in range(ac):
                _an, al = struct.unpack_from(">HI", rest, p)
                p += 6 + al
        return p

    pos = skip_members(pos)
    mcount = struct.unpack_from(">H", rest, pos)[0]
    pos += 2
    patched = 0
    for _ in range(mcount):
        _a, ni, di, ac = struct.unpack_from(">HHHH", rest, pos)
        pos += 8
        mname, mdesc = cf.cp_utf8(ni), cf.cp_utf8(di)
        for _ in range(ac):
            an, al = struct.unpack_from(">HI", rest, pos)
            info = pos + 6
            if mname == "keyPressed" and mdesc == "(CI)V" and cf.cp_utf8(an) == "Code":
                clen = struct.unpack_from(">I", rest, info + 4)[0]
                cstart = info + 8
                code = bytes(rest[cstart:cstart + clen])
                matches = list(TAIL_PATTERN.finditer(code))
                if len(matches) != 1:
                    raise SystemExit(f"{name}: expected 1 keyPressed tail, found {len(matches)}")
                m = matches[0]
                if m.end() - m.start() != EXPECTED_LEN:
                    raise SystemExit(f"{name}: unexpected tail width {m.end() - m.start()}")
                ifne_off, _allowed_idx, ifeq_off, _valueof_idx, insert_idx = m.groups()
                if ifne_off != b"\x00\x12" or ifeq_off != b"\x00\x0b":
                    raise SystemExit(f"{name}: unexpected branch offsets {ifne_off.hex()} / {ifeq_off.hex()}")
                new_bytes = (
                    b"\x1d\x9a" + ifne_off          # iload_3; ifne return
                    + b"\x2a\x1b\x1c"               # aload_0; iload_1; iload_2
                    + b"\xb8" + struct.pack(">H", helper_ref)
                    + b"\xb6" + insert_idx
                    + b"\x00" * 6                   # pad to 19 bytes
                )
                if len(new_bytes) != EXPECTED_LEN:
                    raise SystemExit(f"{name}: replacement width {len(new_bytes)}")
                code = code[:m.start()] + new_bytes + code[m.end():]
                rest[cstart:cstart + clen] = code
                patched += 1
            pos = info + al
    if patched != 1:
        raise SystemExit(f"{name}: keyPressed tail not patched ({patched})")

    out = bytearray(cf.data[:4])
    out += struct.pack(">HH", cf.minor, cf.major)
    out += struct.pack(">H", len(cf.cp) + len(pool.raw))
    for i in range(1, len(cf.cp)):
        if cf.cp[i] is not None:
            out += cf.cp[i].raw
    for raw in pool.raw:
        out += raw
    out += rest

    check = ClassFile.parse(name, bytes(out))
    has_helper = False
    for e in check.cp:
        if e is not None and e.tag == 10:
            ci, _nti = e.value
            if check.cp_utf8(check.cp[ci].value) == HELPER_OWNER:
                has_helper = True
    if not has_helper:
        raise SystemExit(f"{name}: self-check failed (helper ref missing)")
    return bytes(out), patched


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    if not HELPER_CLASS.exists():
        raise SystemExit(f"missing {HELPER_CLASS}\ncompile SafeInput.java first")
    helper = HELPER_CLASS.read_bytes()
    if ClassFile.parse(HELPER_PATH, helper).major != 52:
        raise SystemExit("SafeInput.class must be Java 8 (major 52)")

    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}
    if HELPER_PATH in data:
        raise SystemExit("input jar already contains SafeInput.class")

    for name in TARGET_CLASSES:
        patched, n = patch_class(name, data[name])
        data[name] = patched
        print(f"patched {name}: {n} keyPressed tail")

    data[HELPER_PATH] = helper
    anchor = "com/gtnhplanner/compat/SafeItems.class"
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
