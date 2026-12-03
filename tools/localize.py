"""Apply literal-only localization to the extracted GTNH Planner jar tree.

Usage:
    python tools/localize.py work/orig work/localized tools/translations.json

Design rules enforced here:
  * only CONSTANT_Utf8 entries whose incoming references are all CONSTANT_String
    are rewritten (classfile.ClassFile.safe_string_utf8);
  * every CP index, every bytecode byte and every attribute is untouched;
  * strings used by class/field/method names, descriptors, signatures, annotations,
    bootstrap methods or modules are refused by the class-file layer;
  * ACTION_PREFIXES prefixes are preserved verbatim;
  * every `\\u0001` placeholder in a StringConcat recipe is preserved.
"""
from __future__ import annotations

import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from classfile import ClassFile, ClassFormatError, iter_class_files

# These are never rewritten, even if a translation table contains them.
NEVER_EXACT = {
    "INTERNAL",
    "MACHINES",
    "recipes",
    # Tip.ACTION_PREFIXES and the parser's internal input keys.
    "Click: ",
    "Left click: ",
    "Right click: ",
    "Middle click: ",
    "Wheel: ",
    "Drag: ",
    "Double-click: ",
    "R, U: ",
    "LEFT",
    "RIGHT",
    "MIDDLE",
    "WHEEL",
    "DRAG",
    "KEY",
    "Double",
}

ACTION_PREFIXES = (
    "Click: ",
    "Left click: ",
    "Right click: ",
    "Middle click: ",
    "Wheel: ",
    "Drag: ",
    "Double-click: ",
    "R, U: ",
)


def glob_match(path: str, pattern: str) -> bool:
    from fnmatch import fnmatchcase
    return fnmatchcase(path, pattern)


def load_table(path: Path) -> dict:
    table = json.loads(path.read_text(encoding="utf-8"))
    for key in ("global", "scoped", "never_global"):
        table.setdefault(key, {})
    if not isinstance(table["global"], dict):
        raise ValueError("translations.global must be an object")
    return table


def localize_tip_prefixes(text: str) -> str:
    """Translate display prefixes while leaving the parser's constants alone.

    Every replacement keeps the §7/§8 colour code.  The parser array in Tip is
    not modified; these lines become ordinary muted tooltip rows, which is the
    intended trade-off for fully Chinese hover text.
    """
    pairs = (
        ("§7Click or middle click: ", "§7点击或中键："),
        ("§7Middle-click：", "§7中键："),
        ("§7Click: ", "§7点击："),
        ("§7Middle click: ", "§7中键："),
        ("§7Right-click: ", "§7右键："),
        ("§7Right click: ", "§7右键："),
        ("§7Wheel: ", "§7滚轮："),
        ("§7R, U: ", "§7R、U："),
        ("§7Shift-click: ", "§7Shift+点击："),
        ("§8Double-click: ", "§8双击："),
        ("§8Right click: ", "§8右键："),
        ("  Right-click: ", "  右键："),
        ("  Middle click: ", "  中键："),
        ("  Click: ", "  点击："),
        ("Click: ", "点击："),
    )
    for old, new in pairs:
        text = text.replace(old, new)
    return text


def check_replacement(source: str, target: str) -> None:
    if not target:
        raise ValueError(f"empty translation for {source!r}")
    if source.count("\u0001") != target.count("\u0001"):
        raise ValueError(
            f"placeholder count changed for {source!r} -> {target!r} "
            f"({source.count(chr(1))} vs {target.count(chr(1))})"
        )


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    src, dst, table_path = map(Path, sys.argv[1:])
    table = load_table(table_path)
    global_map: dict[str, str] = table["global"]
    scoped: dict[str, dict[str, str]] = table["scoped"]
    never_global = set(table.get("never_global", [])) | NEVER_EXACT

    for s, t in global_map.items():
        check_replacement(s, t)
    for cls, entries in scoped.items():
        for s, t in entries.items():
            check_replacement(s, t)

    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)

    stats = {
        "classes_total": 0,
        "classes_changed": 0,
        "utf8_literals_changed": 0,
        "string_refs_changed": 0,
        "by_class": {},
        "missing_translations": [],
        "skipped_never": [],
        "skipped_prefix": [],
    }
    matched_sources: set[str] = set()
    changed_files: set[str] = set()
    translation_counts: Counter[str] = Counter()

    # Copy non-class files verbatim; classes are rebuilt below.
    for p in sorted(src.rglob("*")):
        if p.is_file() and p.suffix != ".class":
            rel = p.relative_to(src)
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)

    classes = list(iter_class_files(src))
    for p in classes:
        stats["classes_total"] += 1
        rel = p.relative_to(src).as_posix()
        cf = ClassFile.parse(p)
        # The mod's own classes only. Do not touch shaded dependencies.
        is_mod = (
            rel.startswith("com/gtnhplanner/")
            or rel.startswith("META-INF/versions/25/com/gtnhplanner/")
        )
        replacements: dict[int, str] = {}
        if is_mod:
            class_map: dict[str, str] = dict(global_map)
            for pattern, entries in scoped.items():
                if glob_match(rel, pattern):
                    class_map.update(entries)
            for uidx, source in cf.safe_strings():
                if source in never_global:
                    # Display-only OverviewRail section headers; all other
                    # occurrences of these internal keys stay untouched.
                    display_exception = (
                        source in {"INTERNAL", "MACHINES"}
                        and rel.endswith("com/gtnhplanner/ui/OverviewRail.class")
                    )
                    if not display_exception:
                        if source in class_map:
                            stats["skipped_never"].append({"file": rel, "text": source})
                        continue
                if source not in class_map:
                    continue
                target = class_map[source]
                target = localize_tip_prefixes(target)
                check_replacement(source, target)
                if target == source:
                    continue
                replacements[uidx] = target
                matched_sources.add(source)
                translation_counts[source] += sum(
                    1 for sidx, txt in cf.string_values.items()
                    if txt == source and cf.cp[sidx].value == uidx
                )
        if replacements:
            new_data = cf.rewrite(replacements)
            # Safety: reparse the result before it is written.
            check = ClassFile.parse(p, new_data)
            if check.safe_strings() == cf.safe_strings():
                raise ClassFormatError(f"{rel}: rewrite did not take effect")
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(new_data)
            changed_files.add(rel)
            stats["classes_changed"] += 1
            stats["utf8_literals_changed"] += len(replacements)
            stats["string_refs_changed"] += sum(
                1 for s in cf.string_values.values() if s in replacements_source_values(cf, replacements)
            )
            stats["by_class"][rel] = {
                "utf8_literals": len(replacements),
                "texts": sorted(replacements_source_values(cf, replacements)),
            }
        else:
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)

    # Missing explicit dictionary entries: report, not fatal (the jar version may
    # not contain every historical phrase).
    explicit_sources = set(global_map)
    for entries in scoped.values():
        explicit_sources.update(entries)
    stats["missing_translations"] = sorted(
        s for s in explicit_sources if s not in matched_sources and s not in never_global
    )
    stats["translated_distinct"] = len(translation_counts)
    stats["translation_occurrences"] = sum(translation_counts.values())
    stats["translation_counts"] = dict(sorted(translation_counts.items()))
    Path("work/localization-log.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in stats.items() if k not in ("by_class", "translation_counts")}, ensure_ascii=False, indent=1))
    print(f"changed class files: {len(changed_files)}")
    print(f"translated distinct literals: {stats['translated_distinct']}")
    return 0


def replacements_source_values(cf: ClassFile, replacements: dict[int, str]) -> set[str]:
    return {text for uidx, text in cf.safe_strings() if uidx in replacements}


if __name__ == "__main__":
    raise SystemExit(main())
