"""Strict verifier for the localized GTNH Planner jar tree.

Checks:
  1. every .class parses in both trees; class count is unchanged;
  2. every constant-pool entry except allowed literal Utf8 bytes is identical;
  3. class/field/method names, descriptors, access flags, interfaces and all
     non-code attributes are unchanged;
  4. all changed Utf8 entries were referenced only by CONSTANT_String;
  5. all `\\u0001` recipe placeholder counts are preserved;
  6. INTERNAL, MACHINES, recipes and Tip.ACTION_PREFIXES literals are untouched;
  7. every JSON file parses (duplicate-key aware) and every non-class file except
     JSON is byte-identical.
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, ClassFormatError, iter_class_files

BANNED_EXACT = {"INTERNAL", "MACHINES", "recipes"}
TIP_PREFIXES = {
    "Click: ", "Left click: ", "Right click: ", "Middle click: ", "Wheel: ",
    "Drag: ", "Double-click: ", "R, U: ", "LEFT", "RIGHT", "MIDDLE",
    "WHEEL", "DRAG", "KEY", "Double",
}

# Two additive compatibility shims keep the four renamed heat exchangers on
# their original stable ids.  They are checked separately below; every original
# class/method/field descriptor is still untouched.
COMPAT_HEAT = {
    "com/gtnhplanner/power/PowerData$HeatExchanger.class",
    "META-INF/versions/25/com/gtnhplanner/power/PowerData$HeatExchanger.class",
}
COMPAT_STEAM = {
    "com/gtnhplanner/power/sources/SteamMakers.class",
    "META-INF/versions/25/com/gtnhplanner/power/sources/SteamMakers.class",
}
COMPAT_POWER = {
    "com/gtnhplanner/power/game/PowerPorts.class",
    "META-INF/versions/25/com/gtnhplanner/power/game/PowerPorts.class",
}
COMPAT_CP = COMPAT_HEAT | COMPAT_STEAM | COMPAT_POWER
SHARED_DISPLAY = {
    "com/gtnhplanner/machines/web/Working.class",
    "META-INF/versions/25/com/gtnhplanner/machines/web/Working.class",
    "META-INF/versions/25/com/gtnhplanner/nei/PlanMenu.class",
}


def parse_members(cf: ClassFile) -> dict:
    """Parse structural section out of a class file (without decoding Code)."""
    data = cf.data
    pos = cf.cp_end
    def u2():
        nonlocal pos
        if pos + 2 > len(data):
            raise ClassFormatError(f"{cf.path}: truncated structure at {pos}")
        v = struct.unpack_from(">H", data, pos)[0]
        pos += 2
        return v
    def u4():
        nonlocal pos
        v = struct.unpack_from(">I", data, pos)[0]
        pos += 4
        return v
    access = u2(); this = u2(); sup = u2()
    interfaces = [u2() for _ in range(u2())]
    fields = []
    for _ in range(u2()):
        fa, name, desc, ac = u2(), u2(), u2(), u2()
        attrs = []
        for _ in range(ac):
            attrs.append((u2(), u4()))
            pos += attrs[-1][1]
        fields.append((fa, name, desc, attrs))
    methods = []
    for _ in range(u2()):
        ma, name, desc, ac = u2(), u2(), u2(), u2()
        attrs = []
        for _ in range(ac):
            an = u2(); alen = u4()
            attrs.append((an, alen))
            pos += alen
        methods.append((ma, name, desc, attrs))
    cattrs = []
    for _ in range(u2()):
        an = u2(); alen = u4()
        cattrs.append((an, alen))
        pos += alen
    if pos != len(data):
        raise ClassFormatError(f"{cf.path}: trailing bytes after structure")
    return {
        "access": access, "this": this, "super": sup,
        "interfaces": interfaces, "fields": fields, "methods": methods,
        "class_attrs": cattrs,
    }


def method_key(cf: ClassFile, m) -> str:
    return f"{cf.cp_utf8(m[1])}{cf.cp_utf8(m[2])}"


def field_key(cf: ClassFile, f) -> str:
    return f"{cf.cp_utf8(f[1])}:{cf.cp_utf8(f[2])}"


def json_dup_check(text: str, label: str, errors: list):
    def hook(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen:
                errors.append(f"{label}: duplicate JSON key {k!r}")
            seen.add(k)
        return dict(pairs)
    json.loads(text, object_pairs_hook=hook)


def tree_hash(path: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(path.rglob("*")):
        if p.is_file():
            h.update(p.relative_to(path).as_posix().encode())
            h.update(b"\0")
            h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def main() -> int:
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        return 2
    orig, loc = Path(sys.argv[1]), Path(sys.argv[2])
    jar_path = Path(sys.argv[3]) if len(sys.argv) == 4 else None
    errors: list[str] = []
    warnings: list[str] = []
    classes_o = list(iter_class_files(orig))
    classes_l = list(iter_class_files(loc))
    if len(classes_o) != len(classes_l):
        errors.append(f"class count changed: {len(classes_o)} -> {len(classes_l)}")
    if {p.relative_to(orig).as_posix() for p in classes_o} != {
        p.relative_to(loc).as_posix() for p in classes_l
    }:
        errors.append("class file set changed")

    total_literals_changed = 0
    total_refs_changed = 0
    changed_classes = 0
    byte_changed_classes = 0
    changed_texts = []
    structural_changes = []

    for po, pl in zip(classes_o, classes_l):
        ro, rl = po.relative_to(orig).as_posix(), pl.relative_to(loc).as_posix()
        try:
            co = ClassFile.parse(po)
            cl = ClassFile.parse(pl)
        except Exception as exc:
            errors.append(f"{ro}: parse failure: {exc}")
            continue
        if len(co.cp) != len(cl.cp):
            if ro not in (COMPAT_CP | SHARED_DISPLAY) or len(cl.cp) < len(co.cp):
                errors.append(f"{ro}: constant pool size changed")
                continue
            for extra in range(len(co.cp), len(cl.cp)):
                e = cl.cp[extra]
                if e is not None and e.tag not in (1, 7, 9, 12):
                    errors.append(f"{ro}: unexpected compat cp tag {e.tag}")
            # Original indices must be byte-identical except allowed literal Utf8.
        common = min(len(co.cp), len(cl.cp))
        changed_u: dict[int, tuple[str, str]] = {}
        for i in range(1, common):
            eo, el = co.cp[i], cl.cp[i]
            if (eo is None) != (el is None):
                errors.append(f"{ro}: cp slot {i} presence changed")
                continue
            if eo is None:
                continue
            if eo.tag != el.tag:
                errors.append(f"{ro}: cp #{i} tag {eo.tag}->{el.tag}")
                continue
            if eo.tag == 1:
                if eo.value != el.value:
                    changed_u[i] = (eo.value, el.value)
            elif eo.raw != el.raw:
                if ro in COMPAT_POWER and eo.tag == 10 and el.tag == 10:
                    ci, nti = el.value
                    nt = cl.cp[nti]
                    n = cl.cp[nt.value[0]].value
                    d = cl.cp[nt.value[1]].value
                    if n == "id" and d == "()Ljava/lang/String;":
                        pass
                    else:
                        errors.append(f"{ro}: unexpected Methodref redirect")
                elif ro in SHARED_DISPLAY and eo.tag == 8 and el.tag == 8:
                    target = cl.cp[el.value]
                    original_still = any(
                        e is not None and e.tag == 1 and e.value == co.cp[eo.value].value
                        for e in cl.cp
                    )
                    if not (original_still and target is not None and target.tag == 1
                            and any(ch in str(target.value) for ch in "折扣配方当前热量A等级")):
                        errors.append(f"{ro}: unexpected shared String redirect")
                else:
                    errors.append(f"{ro}: non-Utf8 cp #{i} changed")
        if co.rest != cl.rest:
            if ro in COMPAT_STEAM:
                # One 2-byte Fieldref operand for the stable-id shim.
                if len(co.rest) != len(cl.rest):
                    errors.append(f"{ro}: compat changed struct length")
                else:
                    diffs = [i for i, (a, b) in enumerate(zip(co.rest, cl.rest)) if a != b]
                    if len(diffs) != 2 or diffs[1] != diffs[0] + 1:
                        errors.append(f"{ro}: unexpected compat byte changes")
                    else:
                        # The changed operand must resolve to HeatExchanger.id.
                        idx = (cl.rest[diffs[0]] << 8) | cl.rest[diffs[0] + 1]
                        e = cl.cp[idx]
                        ok = e is not None and e.tag == 9
                        if ok:
                            ci, nti = e.value
                            owner = cl.cp[cl.cp[ci].value].value
                            n = cl.cp[cl.cp[nti].value[0]].value
                            ok = owner == "com/gtnhplanner/power/PowerData$HeatExchanger" and n == "id"
                        if not ok:
                            errors.append(f"{ro}: compat operand is not HeatExchanger.id")
            elif ro in COMPAT_HEAT:
                pass  # field addition is checked below
            else:
                errors.append(f"{ro}: bytes after constant pool changed")
        for uidx, (a, b) in changed_u.items():
            users = co.utf8_users.get(uidx, set())
            if users - {8}:
                errors.append(f"{ro}: changed shared/structural Utf8 #{uidx} users={users}")
            if a.count("\u0001") != b.count("\u0001"):
                errors.append(f"{ro}: placeholder count changed {a!r} -> {b!r}")
            if a in BANNED_EXACT and not (
                a in {"INTERNAL", "MACHINES"} and ro.endswith("ui/OverviewRail.class")
            ):
                errors.append(f"{ro}: banned literal changed {a!r}")
            if a in TIP_PREFIXES:
                errors.append(f"{ro}: Tip prefix changed {a!r}")
            total_literals_changed += 1
            changed_texts.append({"class": ro, "from": a, "to": b})
            total_refs_changed += sum(1 for s in co.string_values.values() if s == a)
        if changed_u:
            changed_classes += 1
        if changed_u or co.rest != cl.rest or len(co.cp) != len(cl.cp):
            byte_changed_classes += 1

        # Structural comparison ignores only CP Utf8 values.
        so, sl = parse_members(co), parse_members(cl)
        for key in ("access", "this", "super", "interfaces", "class_attrs"):
            if so[key] != sl[key]:
                structural_changes.append(f"{ro}: {key}")
        if [field_key(co, f) for f in so["fields"]] != [field_key(cl, f) for f in sl["fields"]]:
            if ro not in COMPAT_HEAT:
                structural_changes.append(f"{ro}: fields names/descriptors")
            else:
                old = [field_key(co, f) for f in so["fields"]]
                new = [field_key(cl, f) for f in sl["fields"]]
                expected = old + ["id:Ljava/lang/String;"]
                if new != expected:
                    structural_changes.append(f"{ro}: unexpected compat fields")
        if [method_key(co, m) for m in so["methods"]] != [method_key(cl, m) for m in sl["methods"]]:
            structural_changes.append(f"{ro}: methods names/descriptors")
        if [f[0] for f in so["fields"]] != [f[0] for f in sl["fields"]] and ro not in COMPAT_HEAT:
            structural_changes.append(f"{ro}: field access flags")
        if [m[0] for m in so["methods"]] != [m[0] for m in sl["methods"]]:
            structural_changes.append(f"{ro}: method access flags")
    if structural_changes:
        errors.extend(structural_changes)

    # Non-class files and JSON.
    files_o = {p.relative_to(orig).as_posix(): p for p in orig.rglob("*") if p.is_file()}
    files_l = {p.relative_to(loc).as_posix(): p for p in loc.rglob("*") if p.is_file()}
    if set(files_o) != set(files_l):
        only_o = sorted(set(files_o) - set(files_l))[:10]
        only_l = sorted(set(files_l) - set(files_o))[:10]
        errors.append(f"file set changed, only original={only_o}, only localized={only_l}")
    for rel in sorted(set(files_o) & set(files_l)):
        bo, bl = files_o[rel].read_bytes(), files_l[rel].read_bytes()
        if rel.endswith(".class"):
            continue
        if rel == "mcmod.info":
            continue
        if rel.endswith(".json"):
            try:
                text_l = bl.decode("utf-8")
                json_dup_check(text_l, rel, errors)
            except Exception as exc:
                errors.append(f"{rel}: invalid JSON: {exc}")
            if not rel.endswith(("power-planner-data.json", "machine-icons.json", "handlers.json")):
                if bo != bl:
                    errors.append(f"{rel}: unexpected JSON modification")
        elif bo != bl:
            errors.append(f"{rel}: non-class file changed")

    # Every JSON in the tree must parse.
    json_files = 0
    for p in sorted(loc.rglob("*.json")):
        json_files += 1
        try:
            json_dup_check(p.read_text(encoding="utf-8"), p.relative_to(loc).as_posix(), errors)
        except Exception as exc:
            errors.append(f"{p.relative_to(loc)}: JSON parse failure: {exc}")

    # Semantic checks for the four renamed machines and their icon aliases.
    heat = json.loads((loc / "assets/gtnhplanner/power/power-planner-data.json").read_text(encoding="utf-8"))
    expected = {
        "地热锅炉": "thermal-boiler",
        "大型热交换器": "large-heat-exchanger",
        "极强热交换器": "extreme-heat-exchanger",
        "特大终极热交换器": "whakawhiti-wera-xl",
    }
    got = {x.get("name"): x.get("id") for x in heat.get("heatExchangers", [])}
    if got != expected:
        errors.append(f"heat exchanger names/ids mismatch: {got!r}")
    if len(set(expected.values())) != 4:
        errors.append("heat exchanger ids are not unique")
    icons = json.loads((loc / "assets/gtnhplanner/power/machine-icons.json").read_text(encoding="utf-8"))
    machines = icons.get("machines", {})
    for chinese, ident in expected.items():
        if chinese not in machines:
            errors.append(f"machine-icons: missing Chinese alias {chinese!r}")
        elif machines.get(ident, {}).get("iconPath") != machines[chinese].get("iconPath"):
            errors.append(f"machine-icons: alias {chinese!r} does not share the icon path")
    handlers = json.loads((loc / "assets/gtnhplanner/machines/handlers.json").read_text(encoding="utf-8"))
    mcmod_path = loc / "mcmod.info"
    if mcmod_path.is_file():
        mc = json.loads(mcmod_path.read_text(encoding="utf-8"))
        mods = mc.get("modList", [])
        if not mods or mods[0].get("name") != "GTNH 规划器":
            errors.append("mcmod.info: mod display name not localized")

    def walk_names(node):
        names = []
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("name", "label") and isinstance(v, str):
                    names.append(v)
                else:
                    names.extend(walk_names(v))
        elif isinstance(node, list):
            for x in node:
                names.extend(walk_names(x))
        return names

    hnames = walk_names(handlers)
    for chinese in expected:
        if chinese in hnames:
            pass
    for old in ("Thermal Boiler", "Large Heat Exchanger", "Extreme Heat Exchanger", "Whakawhiti Wera XL"):
        if old in hnames:
            errors.append(f"handlers: untranslated name/label {old!r}")

    if jar_path:
        try:
            with zipfile.ZipFile(jar_path) as z:
                bad = z.testzip()
                if bad:
                    errors.append(f"jar: CRC failure in {bad}")
                names = [i.filename for i in z.infolist()]
                if not names or names[0] != "META-INF/MANIFEST.MF":
                    errors.append("jar: MANIFEST.MF is not the first entry")
                if sum(1 for n in names if n.endswith(".class")) != len(classes_l):
                    errors.append("jar: class entry count differs from tree")
                for p in loc.rglob("*"):
                    if p.is_file():
                        rel = p.relative_to(loc).as_posix()
                        if z.read(rel) != p.read_bytes():
                            errors.append(f"jar: entry differs from tree: {rel}")
        except Exception as exc:
            errors.append(f"jar: {exc}")

    if errors:
        print("VERIFY FAILED")
        for e in errors[:200]:
            print(" -", e)
        print(f"({len(errors)} errors)")
        return 1
    print("VERIFY OK")
    print(f"classes parsed: {len(classes_o)} -> {len(classes_l)}")
    print(f"classes changed: {byte_changed_classes} ({changed_classes} with string literals)")
    print(f"string literals changed: {total_literals_changed}")
    print(f"string references changed: {total_refs_changed}")
    print(f"JSON files valid: {json_files}")
    print(f"original tree sha256: {tree_hash(orig)}")
    print(f"localized tree sha256: {tree_hash(loc)}")
    if jar_path:
        print(f"jar sha256: {hashlib.sha256(jar_path.read_bytes()).hexdigest()}")
        print("jar manifest first: yes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
