# -*- coding: utf-8 -*-
"""Patch the built GTNH Planner jar with a scoped Chinese string table."""
from __future__ import annotations
import json, os, struct, sys, zipfile, hashlib, shutil
from pathlib import Path

sys.path.insert(0, os.path.join("1", "tools"))
from classfile import ClassFile, CPEntry, _encode_mutf8

JAR = os.path.join("1", "backup", "gtnhplanner-0.2.0-beta.3-zh_CN.pre-fix.jar")
OUT = os.path.join("1", "zhfix", "out.jar")
HELPER = os.path.join("1", "zhfix", "classes", "com", "gtnhplanner", "ui", "card", "ReasonWords.class")

# class suffix -> {source: target}
SCOPED = {
    "ui/card/CardFace.class": {
        "crop planted": "株作物",
        "crops planted": "株作物",
        "Runs at its dial.": "按设定值运行。",
        "Runs exactly this many. A gap shows as a forced flow.": "精确运行此数量。缺口会显示为强制流。",
        "the line wants more": "该线路需要更多",
        "short of an input": "缺少输入",
        "an output backs up": "输出堵塞",
        "nothing takes it": "无人消耗它",
        "held back": "受设定限制",
        "to keep it running": "以维持运行",
        "FORCED IN": "强制输入",
        "DEAD LOOP": "死循环",
        "CLOG LOCK": "堵塞锁定",
        "This loop starves itself to a stop. Bring this input in from outside.": "这个循环会因缺料而停摆。请从外部引入该输入。",
        "This loop clogs itself to a stop. A drawer for this output frees it.": "这个循环会因堵塞而停摆。为该输出添加抽屉即可解除。",
        "None running": "无机器运行",
        "An input is short.": "输入不足。",
        "An output has nowhere to go.": "输出无处可去。",
        "Nothing uses what it makes.": "产物无人使用。",
        " The ": " ",
        " drawer's rate holds it back.": " 抽屉的速率限制了它。",
        "the line wants ": "该线路需要 ",
        "wants ": "需要 ",
        "short of ": "缺少 ",
        " has nowhere to go": " 无处可去",
        "nowhere for ": "无处安放 ",
        "nothing takes ": "无人消耗 ",
        "to keep all ": "以维持全部 ",
        " running": " 台运行",
        "Exactly ": "恰好 ",
        "All ": "全部 ",
        " is full.": " 已满。",
        "a card": "一张卡片",
        # MRJ25 indy variants
        "\x01 has nowhere to go": "\x01 无处可去",
        "nowhere for \x01": "无处安放 \x01",
        "short of \x01": "缺少 \x01",
        "the line wants \x01": "该线路需要 \x01",
        "wants \x01": "需要 \x01",
        "nothing takes \x01": "无人消耗 \x01",
        "to keep all \x01 running": "以维持全部 \x01 台运行",
        "Exactly \x01 running": "恰好 \x01 台运行",
        "All \x01 running": "全部 \x01 台运行",
        "\x01 of \x01 running": "\x01 / \x01 台运行",
    },
    "ui/world/Minimap.class": {
        "Open the planner once": "先打开一次规划器",
        "to see your plan here": "即可在此查看规划",
        "Changed: open the planner to update": "已更改：打开规划器以更新",
    },
    "ui/world/PlacementKeys.class": {
        "Focus: on": "聚焦：开",
        "Focus: off": "聚焦：关",
        "Labels: on": "标签：开",
        "Labels: off": "标签：关",
        "A machine is there already": "该处已有机器",
        "Removed from the world": "已从世界中移除",
        "Rotate": "旋转",
        "Pick up": "拾取",
        "Remove": "移除",
        "Focus": "聚焦",
        "Labels": "标签",
        "Hide": "隐藏",
    },
    "ui/world/LinkPicker.class": {
        "One is placed there already": "该处已放置一个",
        "Move ": "移动 ",
        "Moved ": "已移动 ",
        " to ": " 至 ",
        ". Taken from ": "。来源：",
        "Placed ": "已放置 ",
        " at ": "，坐标 ",
        "Click for the next one. ": "点击放置下一个。",
        "Click a block face to place it there. ": "点击方块表面，放置到该处。",
        " x ": " × ",
        "Moved \x01 to \x01, \x01, \x01": "已移动 \x01 至 \x01, \x01, \x01",
        ". Taken from \x01": "。来源：\x01",
        "Placed \x01\x01 at \x01, \x01, \x01\x01": "已放置 \x01\x01，坐标 \x01, \x01, \x01\x01",
        "\x01 x \x01 x \x01": "\x01 × \x01 × \x01",
    },
    "ui/world/LinkTarget.class": {
        "Removed ": "已从世界中移除 ",
        " from the world": " ",
        ". Taken from ": "。来源：",
        "Placed ": "已放置 ",
        " here": " 于此",
        "Removed \x01 from the world": "已从世界中移除 \x01",
        ". Taken from \x01": "。来源：\x01",
        "Placed \x01 here\x01": "已放置 \x01 于此\x01",
    },
    "ui/world/WorldView.class": {
        "Its blocks are in another dimension": "其方块位于另一个维度",
        "That spot is in another dimension": "该地点位于另一个维度",
        "That spot is in ": "该地点位于 ",
        "That spot is in \x01": "该地点位于 \x01",
        " m": " 米",
        "\x01 m": "\x01 米",
        "Machine": "机器",
    },
    "ui/world/PlannerKeys.class": {
        "Task locations: ": "任务位置：",
        "(none)": "（无）",
        "The game's key table is out of reach: the world keys take their keys": "无法访问游戏按键表：世界按键将占用其按键",
    },
    "ui/NoticeBar.class": {
        " more": " 条",
    },
    "ui/SpareTips.class": {
        " more": " 更多",
    },
    "ui/task/TaskActions.class": {
        " more": " 更多",
    },
    "ui/OverviewRail.class": {
        "§7\x01. \x01": "§7\x01：\x01",
    },
}

# Ordinary UI sentences, applied to every class under com/gtnhplanner/ui/.
UI_MAP = json.loads(Path(os.path.join("1", "zhfix", "ui_map.json")).read_text(encoding="utf-8"))
# Tooltips, chat and other user-facing text outside the ui package.
EXTRA_MAP = json.loads(Path(os.path.join("1", "zhfix", "extra_map.json")).read_text(encoding="utf-8"))

def add_utf8(cf, text):
    idx = len(cf.cp)
    cf.cp.append(CPEntry(1, b"", text))
    return idx

def add_class(cf, name):
    u = add_utf8(cf, name)
    idx = len(cf.cp)
    cf.cp.append(CPEntry(7, b"\x07" + struct.pack(">H", u)))
    return idx

def add_name_and_type(cf, name, desc):
    n = add_utf8(cf, name)
    d = add_utf8(cf, desc)
    idx = len(cf.cp)
    cf.cp.append(CPEntry(12, b"\x0c" + struct.pack(">HH", n, d)))
    return idx

def add_methodref(cf, owner, name, desc):
    c = add_class(cf, owner)
    nt = add_name_and_type(cf, name, desc)
    idx = len(cf.cp)
    cf.cp.append(CPEntry(10, b"\x0a" + struct.pack(">HH", c, nt)))
    return idx

def add_string(cf, text):
    u = add_utf8(cf, text)
    idx = len(cf.cp)
    cf.cp.append(CPEntry(8, b"\x08" + struct.pack(">H", u)))
    return idx

def write_class(cf):
    out = bytearray(cf.data[:8])
    out += struct.pack(">H", len(cf.cp))
    for e in cf.cp[1:]:
        if e is None:
            continue
        if e.tag == 1:
            raw = _encode_mutf8(e.value)
            out += b"\x01" + struct.pack(">H", len(raw)) + raw
        else:
            out += e.raw
    out += cf.rest
    return bytes(out)

def patch_rest(cf, old, new, label):
    n = cf.rest.count(old)
    if n != 1:
        raise RuntimeError(f"{cf.path}: {label}: pattern count {n}")
    cf.rest = cf.rest.replace(old, new, 1)

def main():
    zf = zipfile.ZipFile(JAR)
    names = zf.namelist()
    data = {n: zf.read(n) for n in names}
    changed = {}
    replaced = {}

    for name in names:
        if not name.endswith(".class"):
            continue
        if not name.startswith(("com/gtnhplanner/", "META-INF/versions/25/com/gtnhplanner/")):
            continue
        rel = name
        tables = []
        for suffix, table in SCOPED.items():
            if rel.endswith(suffix):
                tables.append(table)
        if "/ui/" in rel:
            tables.append(UI_MAP)
        tables.append(EXTRA_MAP)
        if not tables:
            continue
        cf = ClassFile.parse(name, data[name])
        changes = {}
        hits = []
        for uidx, text in cf.safe_strings():
            for table in tables:
                if text in table:
                    target = table[text]
                    if text.count("\x01") != target.count("\x01"):
                        raise RuntimeError(f"{name}: placeholder mismatch {text!r} -> {target!r}")
                    changes[uidx] = target
                    hits.append(text)
                    break
        if hits:
            raw = write_class_with_text(cf, changes)
            data[name] = raw
            changed[name] = sorted(set(hits))
            replaced[name] = len(hits)

    # CardFace: call ReasonWords.word instead of UpToReason.name in the footer.
    for name in ["com/gtnhplanner/ui/card/CardFace.class",
                 "META-INF/versions/25/com/gtnhplanner/ui/card/CardFace.class"]:
        cf = ClassFile.parse(name, data[name])
        mid = add_methodref(cf, "com/gtnhplanner/ui/card/ReasonWords", "word",
                            "(Lcom/gtnhplanner/data/flowchart/balancer/UpToReason;)Ljava/lang/String;")
        old = b"\x19\x0b\xb6\x01\x54"
        new = b"\x19\x0b\xb8" + struct.pack(">H", mid)
        patch_rest(cf, old, new, "footer word")
        data[name] = write_class(cf)
        changed.setdefault(name, []).append("<footer word -> ReasonWords>")

    # OverviewRail: CardFace.word -> ReasonWords.word (root and MRJ25).  The
    # root hover separator "." is a plain String constant; the MRJ25 one is an
    # indy recipe, so only the word is patched there.
    for name, oldpat, label in (
        ("com/gtnhplanner/ui/OverviewRail.class", b"\xb8\x09\xb8", "rail word"),
        ("META-INF/versions/25/com/gtnhplanner/ui/OverviewRail.class", b"\xb8\x09\xc4", "v25 rail word"),
    ):
        cf = ClassFile.parse(name, data[name])
        wid = add_methodref(cf, "com/gtnhplanner/ui/card/ReasonWords", "word",
                            "(Lcom/gtnhplanner/data/flowchart/balancer/UpToReason;)Ljava/lang/String;")
        patch_rest(cf, oldpat, b"\xb8" + struct.pack(">H", wid), label)
        data[name] = write_class(cf)
        changed.setdefault(name, []).append("<rail word -> ReasonWords>")
    name = "com/gtnhplanner/ui/OverviewRail.class"
    cf = ClassFile.parse(name, data[name])
    sid = add_string(cf, "：")
    patch_rest(cf, b"\x13\x0a\x1a", b"\x13" + struct.pack(">H", sid), "rail separator")
    data[name] = write_class(cf)
    changed[name].append("<rail separator -> ：>")

    # mcmod.info: the mod-list description is a literal too.
    info = json.loads(data["mcmod.info"].decode("utf-8-sig"))
    info["modList"][0]["description"] = "在游戏内规划 GT New Horizons 工厂：一个能自动平衡的 NEI 流程图规划器，并带有共享规划库。"
    info["modList"][0]["credits"] = "基于 Sbancuz 的 PlanNH 构建（github.com/sbancuz/PlanNH）。"
    data["mcmod.info"] = json.dumps(info, ensure_ascii=False, indent="\t").encode("utf-8")
    changed.setdefault("mcmod.info", []).append("<description/credits>")

    # Add helper class.
    helper_name = "com/gtnhplanner/ui/card/ReasonWords.class"
    data[helper_name] = Path(HELPER).read_bytes()

    # Pack: manifest first, original order, helper after RecipeCard.
    order = [n for n in names if not n.endswith("/")]
    order.remove("META-INF/MANIFEST.MF")
    order.insert(0, "META-INF/MANIFEST.MF")
    if helper_name in order:
        raise RuntimeError("helper already present")
    idx = order.index("com/gtnhplanner/ui/card/RecipeCard.class") + 1
    order.insert(idx, helper_name)

    infos = {i.filename: i for i in zf.infolist()}
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in order:
            src = infos.get(n)
            if src is None:
                info = zipfile.ZipInfo(n, date_time=(2026, 11, 14, 10, 20, 30))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                info.create_system = 0
            else:
                info = zipfile.ZipInfo(n, date_time=src.date_time)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = src.external_attr
                info.create_system = src.create_system
            z.writestr(info, data[n])

    Path(os.path.join("1", "zhfix", "changed.json")).write_text(
        json.dumps({k: v for k, v in changed.items()}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print("wrote", OUT, os.path.getsize(OUT))
    print("changed classes", len(changed), "replaced literals", sum(replaced.values()))
    for n in sorted(changed):
        print(" ", n, len(changed[n]))

def write_class_with_text(cf, changes):
    out = bytearray(cf.data[:8])
    out += struct.pack(">H", len(cf.cp))
    for i in range(1, len(cf.cp)):
        e = cf.cp[i]
        if e is None:
            continue
        if e.tag == 1:
            text = changes.get(i, e.value)
            raw = _encode_mutf8(text)
            out += b"\x01" + struct.pack(">H", len(raw)) + raw
        else:
            out += e.raw
    out += cf.rest
    return bytes(out)

if __name__ == "__main__":
    main()
