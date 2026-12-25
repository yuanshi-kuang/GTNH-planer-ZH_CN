# -*- coding: utf-8 -*-
"""Fix issue #3 / #6: "Screen has been disposed" when returning from a NEI recipe screen.

Planner opens NEI recipe screens via GuiCraftingRecipe/GuiUsageRecipe.openRecipeGui
(and GuiRecipe.openTargetRecipe). NEI remembers the current Planner GuiContainerWrapper
in GuiRecipe.prevGui, but ModularUI2 disposes that wrapper's PanelManager when the NEI
screen replaces it. Pressing NEI's "recipe.back" key then calls
displayGuiScreen(prevGui) on the disposed screen and BoardScreen.onResize throws
IllegalStateException: Screen has been disposed.

The patch redirects those NEI entry points (all Planner classes, root + MRJ25) to
compat wrappers that call NEI and then replace the newly opened GuiRecipe.prevGui with
a lightweight PlannerReturn screen. On its first render tick PlannerReturn calls
Planner.open(), creating a fresh GuiContainerWrapper/BoardScreen (fresh PanelManager).

Only CONSTANT_Methodref owner indices change; no bytecode, offsets, frames or
method descriptors are modified.

Usage (from the repository root):
    python zhfix/apply_issue3.py [input.jar] [output.jar]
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

HELPER_NAMES = (
    "com/gtnhplanner/compat/PlannerReturn",
    "com/gtnhplanner/compat/SafeOpen",
    "com/gtnhplanner/compat/SafeCraftRecipe",
    "com/gtnhplanner/compat/SafeUsageRecipe",
    "com/gtnhplanner/compat/SafeTargetRecipe",
)
HELPER_PATHS = tuple(n + ".class" for n in HELPER_NAMES)
DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out_issue3.jar"

RULES = (
    (
        "codechicken/nei/recipe/GuiCraftingRecipe",
        "openRecipeGui",
        "(Ljava/lang/String;[Ljava/lang/Object;)Z",
        "com/gtnhplanner/compat/SafeCraftRecipe",
    ),
    (
        "codechicken/nei/recipe/GuiUsageRecipe",
        "openRecipeGui",
        "(Ljava/lang/String;[Ljava/lang/Object;)Z",
        "com/gtnhplanner/compat/SafeUsageRecipe",
    ),
    (
        "codechicken/nei/recipe/GuiRecipe",
        "openTargetRecipe",
        "(Lcodechicken/nei/recipe/Recipe$RecipeId;)I",
        "com/gtnhplanner/compat/SafeTargetRecipe",
    ),
)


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


def patch_class(name: str, data: bytes) -> tuple[bytes, list[str]]:
    cf = ClassFile.parse(name, data)
    pool = PoolEditor(cf)
    class_cache: dict[str, int] = {}
    replaced: dict[int, bytes] = {}
    hit_desc: list[str] = []

    for i, e in enumerate(cf.cp):
        if e is None or e.tag != 10:
            continue
        ci, nti = e.value
        owner = cf.cp_utf8(cf.cp[ci].value)
        nt = cf.cp[nti]
        mname, mdesc = cf.cp_utf8(nt.value[0]), cf.cp_utf8(nt.value[1])
        for r_owner, r_name, r_desc, helper in RULES:
            if owner == r_owner and mname == r_name and mdesc == r_desc:
                if helper not in class_cache:
                    class_cache[helper] = pool.cls(helper)
                new_class = class_cache[helper]
                # CONSTANT_Methodref raw = tag(0a) + class_index(2) + name_and_type(2)
                replaced[i] = b"\x0a" + struct.pack(">HH", new_class, nti)
                hit_desc.append(f"{owner}.{mname}{mdesc} -> {helper}")
                break

    if not hit_desc:
        return data, []

    out = bytearray(cf.data[:4])
    out += struct.pack(">HH", cf.minor, cf.major)
    out += struct.pack(">H", len(cf.cp) + len(pool.raw))
    for i in range(1, len(cf.cp)):
        if i in replaced:
            out += replaced[i]
        elif cf.cp[i] is not None:
            out += cf.cp[i].raw
    for raw in pool.raw:
        out += raw
    out += cf.rest

    # Self-check: patched class parses and now references the helper owner.
    check = ClassFile.parse(name, bytes(out))
    helper_refs = set()
    for e in check.cp:
        if e is not None and e.tag == 10:
            ci, _nti = e.value
            o = check.cp_utf8(check.cp[ci].value)
            if o in HELPER_NAMES:
                helper_refs.add(o)
    expected_helpers = {r[3] for r in RULES}
    if not helper_refs or not helper_refs <= expected_helpers:
        raise SystemExit(f"{name}: self-check failed, helper refs = {helper_refs}")
    return bytes(out), hit_desc


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT

    helper_files = {}
    for path in HELPER_PATHS:
        src = ZHIX / "classes" / Path(path)
        if not src.exists():
            raise SystemExit(
                f"missing {src}\ncompile the compat helpers first (see V1.3-修复记录.md)"
            )
        data = src.read_bytes()
        cf = ClassFile.parse(path, data)
        if cf.major != 52:
            raise SystemExit(f"{path} must be Java 8 (major 52), got {cf.major}")
        helper_files[path] = data

    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}
    for n in HELPER_PATHS:
        if n in data:
            raise SystemExit(f"input jar already contains {n}")

    total_hits = 0
    changed_classes = []
    for name in order:
        if not name.endswith(".class"):
            continue
        if not (name.startswith("com/gtnhplanner/") or name.startswith("META-INF/versions/25/com/gtnhplanner/")):
            continue
        patched, hits = patch_class(name, data[name])
        if hits:
            data[name] = patched
            changed_classes.append(name)
            total_hits += len(hits)
            for h in hits:
                print(f"{name}: {h}")

    if total_hits == 0:
        raise SystemExit("no NEI recipe-screen call sites matched (already patched?)")

    for path, blob in helper_files.items():
        data[path] = blob
    anchor = "com/gtnhplanner/compat/SafeRecipe.class"
    pos = order.index(anchor) + 1 if anchor in order else len(order)
    for path in HELPER_PATHS:
        if path not in order:
            order.insert(pos, path)
            pos += 1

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
    print(f"patched {len(changed_classes)} class files, {total_hits} method refs")
    print(f"wrote {outp} ({outp.stat().st_size} bytes)")
    print(f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
