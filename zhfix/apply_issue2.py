# -*- coding: utf-8 -*-
"""Fix issue #2: localize remaining English UI strings in the Task board (ui/task).

Adds scoped original -> Chinese strings for the visible English labels left in
com/gtnhplanner/ui/task/*.class (root + META-INF/versions/25 mirrors).
Only literal-only CONSTANT_Utf8 entries are rewritten through ClassFile.rewrite();
internal keys, enum kinds, printf/date/regex formats are intentionally untouched.

Usage (from the repository root):
    python zhfix/apply_issue2.py [input.jar] [output.jar]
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

DEFAULT_IN = ROOT / "gtnhplanner-0.2.0-beta.3-zh_CN.jar"
DEFAULT_OUT = ZHIX / "out_issue2.jar"

# Scoped translations: class name -> {original literal: Chinese literal}
TASK_TRANSLATIONS: dict[str, dict[str, str]] = {
    "com/gtnhplanner/ui/task/TaskLook": {
        "To do": "待办",
        "Doing": "进行中",
        "Blocked": "阻塞",
        "Done": "已完成",
        "High": "高",
        "Medium": "中",
        "Low": "低",
        " day": " 天",
        " days": " 天",
        "just now": "刚刚",
        "In ": "在",
        " for ": "中 ",
        "m ago": " 分钟前",
        "h ago": " 小时前",
        "d ago": " 天前",
        "mo ago": " 个月前",
        "You": "你",
    },
    "com/gtnhplanner/ui/task/TaskBoardView": {
        "New task": "新建任务",
        "Tasks": "任务",
        " task": " 个任务",
        " tasks": " 个任务",
        "Board": "看板",
        "Chain": "链条",
        "Priority": "优先级",
        "Open it": "打开它",
        "Move it": "移动",
        "More": "更多",
        "Open": "打开",
        "Move to ": "移到 ",
    },
    "com/gtnhplanner/ui/task/TaskChainView": {
        "Not linked": "未关联",
        " task": " 个任务",
        " tasks": " 个任务",
        "Open it": "打开它",
        "Chain ": "链条 ",
    },
    "com/gtnhplanner/ui/task/TaskPanel$Page": {
        "Status": "状态",
        "Notes": "备注",
        "Things": "关联项",
        "Show": "显示",
        "Copy": "复制",
        "Comments": "评论",
        "Someone": "某人",
        "Priority": "优先级",
        "People": "参与者",
        "Waiting on": "等待任务",
        "Unblocks": "解锁任务",
        "Board": "看板",
        "Time": "时间",
        "Task board": "任务看板",
        "you": "你",
        "You": "你",
        "Not known": "未知",
        "Add": "添加",
        "Assign": "指派",
        "Assign me": "指派给我",
        "made": "创建人",
        " by ": " ",
        " · done ": " · 完成于 ",
        ". Done ": "。完成于 ",
        ", ": "，",
    },
    "com/gtnhplanner/ui/task/TaskPanel": {
        "Comment": "评论",
        "Add notes": "添加备注",
        "Task board": "任务看板",
        "Name it": "命名",
        "Mark done": "标记完成",
        "On it": "参与中",
        "Waiting on": "等待任务",
        "Open it": "打开它",
        "Move it": "移动",
        "More": "更多",
        "Copied ": "已复制 ",
        " (you)": "（你）",
    },
    "com/gtnhplanner/ui/task/TaskActions": {
        " task": " 个任务",
        " tasks": " 个任务",
        "New task": "新建任务",
        "Open": "打开",
        "Added ": "已添加 ",
        " to '": " 到 '",
        "Build ": "建造 ",
        " and ": " 和 ",
        " machines": " 台机器",
        " 更多": " 项",
    },
    "com/gtnhplanner/ui/task/TaskThings": {
        "A machine": "某台机器",
        "Screenshot": "截图",
        "Taken ": "截于 ",
        "On ": "在 ",
        "placed ": "距离 ",
    },
    "com/gtnhplanner/ui/task/PictureView": {
        "Screenshot": "截图",
        "Taken ": "截于 ",
    },
    "com/gtnhplanner/ui/task/TaskPictures": {
        "Screenshot": "截图",
    },
}


# META-INF/versions/25 classes were compiled by javac 25 with indy string concatenation:
# combined templates such as "In \x01 for \x01" replace the separate root literals.
C = "\x01"
TASK_TRANSLATIONS_V25: dict[str, dict[str, str]] = {
    "com/gtnhplanner/ui/task/TaskLook": {
        "To do": "待办",
        "Doing": "进行中",
        "Blocked": "阻塞",
        "Done": "已完成",
        "High": "高",
        "Medium": "中",
        "Low": "低",
        " day": " 天",
        " days": " 天",
        "just now": "刚刚",
        "You": "你",
        f"In {C} for {C}": f"在{C}中 {C}",
        f"In {C} {C}": f"在{C} {C}",
        f"{C}m ago": f"{C} 分钟前",
        f"{C}h ago": f"{C} 小时前",
        f"{C}d ago": f"{C} 天前",
        f"{C}mo ago": f"{C} 个月前",
    },
    "com/gtnhplanner/ui/task/TaskBoardView": {
        "New task": "新建任务",
        "Tasks": "任务",
        " task": " 个任务",
        " tasks": " 个任务",
        "Board": "看板",
        "Chain": "链条",
        "Priority": "优先级",
        "Open it": "打开它",
        "Move it": "移动",
        "More": "更多",
        "Open": "打开",
        f"Add a task to {C}": f"添加任务到 {C}",
        f"Move to {C}": f"移到 {C}",
    },
    "com/gtnhplanner/ui/task/TaskChainView": {
        "Not linked": "未关联",
        " task": " 个任务",
        " tasks": " 个任务",
        "Open it": "打开它",
        f"Chain {C}": f"链条 {C}",
    },
    "com/gtnhplanner/ui/task/TaskPanel$Page": {
        "Status": "状态",
        "Notes": "备注",
        "Things": "关联项",
        "Show": "显示",
        "Copy": "复制",
        "Comments": "评论",
        "Someone": "某人",
        "Priority": "优先级",
        "People": "参与者",
        "Waiting on": "等待任务",
        "Unblocks": "解锁任务",
        "Board": "看板",
        "Time": "时间",
        "Task board": "任务看板",
        "you": "你",
        "You": "你",
        "Not known": "未知",
        "Add": "添加",
        "Assign": "指派",
        "Assign me": "指派给我",
        f" by {C}": f" {C}",
        f"made{C}{C}": f"创建人{C}{C}",
        f"{C} · done {C}": f"{C} · 完成于 {C}",
        f"{C}, {C}": f"{C}，{C}",
        f"{C}. Done {C}": f"{C}。完成于 {C}",
    },
    "com/gtnhplanner/ui/task/TaskPanel": {
        "Comment": "评论",
        "Add notes": "添加备注",
        "Task board": "任务看板",
        "Name it": "命名",
        "Mark done": "标记完成",
        "On it": "参与中",
        "Waiting on": "等待任务",
        "Open it": "打开它",
        "Move it": "移动",
        "More": "更多",
        f"Copied {C}": f"已复制 {C}",
        f"{C} (you)": f"{C}（你）",
    },
    "com/gtnhplanner/ui/task/TaskActions": {
        " task": " 个任务",
        " tasks": " 个任务",
        "New task": "新建任务",
        "Open": "打开",
        f"{C} machines": f"{C} 台机器",
        f"Added {C} to '{C}'": f"已添加 {C} 到 '{C}'",
        f"Build {C}": f"建造 {C}",
        f"Build {C} and {C}": f"建造 {C} 和 {C}",
        f"Build {C} and {C} more": f"建造 {C} 和另外 {C} 项",
    },
    "com/gtnhplanner/ui/task/TaskThings": {
        "A machine": "某台机器",
        "Screenshot": "截图",
        f"Its card is gone from {C}": f"其卡片已从以下规划消失：{C}",
        f"On {C}": f"在 {C}",
        f"placed {C}": f"距离 {C}",
        f"Dimension {C}": f"维度 {C}",
        f"Taken {C}": f"截于 {C}",
    },
    "com/gtnhplanner/ui/task/PictureView": {
        "Screenshot": "截图",
        f"Taken {C}": f"截于 {C}",
    },
    "com/gtnhplanner/ui/task/TaskPictures": {
        "Screenshot": "截图",
    },
}


def patch_ldc_code(cf: ClassFile, rest: bytes, redirects: dict[int, int]) -> tuple[bytes, dict[int, int]]:
    """Rewrite ldc_w operands that load redirected CONSTANT_String indices (same width)."""
    buf = bytearray(rest)
    counts = {old: 0 for old in redirects}
    patterns = {old: b"\x13" + struct.pack(">H", old) for old in redirects}

    pos = 6
    intf = struct.unpack_from(">H", buf, pos)[0]
    pos += 2 + 2 * intf

    def skip_members(p: int) -> int:
        count = struct.unpack_from(">H", buf, p)[0]
        p += 2
        for _ in range(count):
            _a, _n, _d, ac = struct.unpack_from(">HHHH", buf, p)
            p += 8
            for _ in range(ac):
                _an, al = struct.unpack_from(">HI", buf, p)
                p += 6 + al
        return p

    pos = skip_members(pos)
    mcount = struct.unpack_from(">H", buf, pos)[0]
    pos += 2
    for _ in range(mcount):
        _a, _n, _d, ac = struct.unpack_from(">HHHH", buf, pos)
        pos += 8
        for _ in range(ac):
            an, al = struct.unpack_from(">HI", buf, pos)
            info = pos + 6
            if cf.cp_utf8(an) == "Code":
                clen = struct.unpack_from(">I", buf, info + 4)[0]
                cstart = info + 8
                cend = cstart + clen
                for old, pat in patterns.items():
                    s = cstart
                    while True:
                        i = buf.find(pat, s, cend)
                        if i < 0:
                            break
                        buf[i + 1:i + 3] = struct.pack(">H", redirects[old])
                        counts[old] += 1
                        s = i + 3
            pos = info + al
    return bytes(buf), counts


def patch_variant(name: str, data: bytes, mapping: dict[str, str]) -> tuple[bytes, int]:
    cf = ClassFile.parse(name, data)
    changes: dict[int, str] = {}
    found: set[str] = set()
    for uidx, text in cf.safe_strings():
        if text in mapping:
            changes[uidx] = mapping[text]
            found.add(text)
    missing = sorted(set(mapping) - found)
    if not missing and not changes:
        raise SystemExit(f"{name}: nothing to rewrite")

    # Literals that share a Utf8 entry with a method/field name are not "safe":
    # add a fresh Utf8+String entry and repoint their ldc_w operands instead.
    shared_texts = list(missing)
    total = len(changes)
    if shared_texts:
        # Find CONSTANT_String entries holding the shared text.
        old_strings: dict[int, str] = {}
        for i, e in enumerate(cf.cp):
            if e is not None and e.tag == 8:
                text = cf.cp_utf8(e.value)
                if text in shared_texts:
                    old_strings[i] = text
        unresolved = [t for t in shared_texts if t not in old_strings.values()]
        if unresolved:
            raise SystemExit(f"{name}: literals not found (even as String constants): {unresolved}")
        base = len(cf.cp)
        extra: list[bytes] = []
        redirects: dict[int, int] = {}
        for old_idx, text in old_strings.items():
            raw = _encode_mutf8(mapping[text])
            utf_idx = base + len(extra)
            extra.append(b"\x01" + struct.pack(">H", len(raw)) + raw)
            str_idx = base + len(extra)
            extra.append(b"\x08" + struct.pack(">H", utf_idx))
            redirects[old_idx] = str_idx
        new_rest, counts = patch_ldc_code(cf, cf.rest, redirects)
        for old_idx, new_idx in redirects.items():
            if counts.get(old_idx, 0) == 0:
                raise SystemExit(f"{name}: no ldc_w use found for shared literal {old_strings[old_idx]!r}")
            total += counts[old_idx]
        out = bytearray(cf.data[:4])
        out += struct.pack(">HH", cf.minor, cf.major)
        out += struct.pack(">H", len(cf.cp) + len(extra))
        for i in range(1, len(cf.cp)):
            e = cf.cp[i]
            if e is None:
                continue
            if i in changes:
                raw = _encode_mutf8(changes[i])
                out += b"\x01" + struct.pack(">H", len(raw)) + raw
            else:
                out += e.raw
        for raw in extra:
            out += raw
        out += new_rest
        return bytes(out), total

    patched = cf.rewrite(changes)
    return patched, total


def main() -> int:
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    zin = zipfile.ZipFile(inp)
    infos = {i.filename: i for i in zin.infolist() if not i.filename.endswith("/")}
    order = [i.filename for i in zin.infolist() if not i.filename.endswith("/")]
    data = {n: zin.read(n) for n in order}

    total = 0
    changed_classes = 0
    for cls, mapping in TASK_TRANSLATIONS.items():
        variants = [(cls + ".class", mapping)]
        mirror = "META-INF/versions/25/" + cls + ".class"
        if mirror in data:
            variants.append((mirror, TASK_TRANSLATIONS_V25.get(cls, {})))
        for variant, variant_map in variants:
            if variant not in data:
                raise SystemExit(f"missing class in jar: {variant}")
            if not variant_map:
                raise SystemExit(f"{variant}: no v25 translation table")
            patched, n = patch_variant(variant, data[variant], variant_map)
            data[variant] = patched
            total += n
            changed_classes += 1
            print(f"{variant}: rewrote {n} literals")

    outp.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(outp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        for name in order:
            src = infos[name]
            info = zipfile.ZipInfo(name, date_time=src.date_time)
            info.external_attr = src.external_attr
            info.create_system = src.create_system
            info.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(info, data[name])

    digest = hashlib.sha256(outp.read_bytes()).hexdigest()
    print(f"patched {changed_classes} class files, {total} literal slots")
    print(f"wrote {outp} ({outp.stat().st_size} bytes)")
    print(f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
