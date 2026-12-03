"""Apply the data-layer localization described in stage 3.

* power-planner-data.json  : rename the four heat exchangers.
* machine-icons.json       : add exact Chinese-name alias keys (same object).
* handlers.json            : rename matching `name` and `label` values only.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

RENAMES = {
    "Thermal Boiler": "地热锅炉",
    "Large Heat Exchanger": "大型热交换器",
    "Extreme Heat Exchanger": "极强热交换器",
    "Whakawhiti Wera XL": "特大终极热交换器",
}

CANONICAL = {
    "地热锅炉": "thermal-boiler",
    "大型热交换器": "large-heat-exchanger",
    "极强热交换器": "extreme-heat-exchanger",
    "特大终极热交换器": "whakawhiti-wera-xl",
}

COIL_LABELS = {
    "Cupronickel": "白铜",
    "Kanthal": "坎塔尔合金",
    "Nichrome": "镍铬合金",
    "TPV-Alloy": "钛铂钒",
    "HSS-G": "高速钢-G",
    "HSS-S": "高速钢-S",
    "Naquadah": "硅岩",
    "Naquadah Alloy": "硅岩合金",
    "Trinium": "三元金属",
    "Electrum Flux": "通流琥珀金",
    "Awakened Draconium": "觉醒龙锭",
    "Infinity": "无尽",
    "Hypogen": "海珀珍",
    "Eternal": "永恒",
    "Heating Coil": "加热线圈",
    "Field Restriction Coil": "场约束线圈",
    "Advanced Field Restriction Coil": "高级场约束线圈",
    "Ultimate Field Restriction Coil": "终极场约束线圈",
    "Temporal Field Restriction Coil": "时间场约束线圈",
    "Field Coil": "场线圈",
    "Solenoid": "螺线管",
}

# Solenoid superconductor coil tiers: display `name` only; `key`/`label` stay.
SOLENOID_TIERS = {
    "MV Solenoid Superconductor Coil": "MV 螺线管超导线圈",
    "HV Solenoid Superconductor Coil": "HV 螺线管超导线圈",
    "EV Solenoid Superconductor Coil": "EV 螺线管超导线圈",
    "IV Solenoid Superconductor Coil": "IV 螺线管超导线圈",
    "LuV Solenoid Superconductor Coil": "LuV 螺线管超导线圈",
    "ZPM Solenoid Superconductor Coil": "ZPM 螺线管超导线圈",
    "UV Solenoid Superconductor Coil": "UV 螺线管超导线圈",
    "UHV Solenoid Superconductor Coil": "UHV 螺线管超导线圈",
    "UEV Solenoid Superconductor Coil": "UEV 螺线管超导线圈",
    "UIV Solenoid Superconductor Coil": "UIV 螺线管超导线圈",
    "UMV Solenoid Superconductor Coil": "UMV 螺线管超导线圈",
}

# Display-only machine labels; ids, machineType and lookup keys stay English.
MACHINE_LABELS = {
    "Helioflare Power Forge": "太阳烈焰能量锻炉",
    "Baryonic Perfection": "重子完美",
    "Absolute Baryonic Perfection Purification Unit": "绝对重子完美净化单元",
}


POWER_NAMES = {
    "Vacuum Reactor": "核反应堆",
    "Small Coal Boiler": "青铜燃煤锅炉",
    "Large Coal Boiler": "钢燃煤锅炉",
    "Solar Boiler": "青铜太阳能锅炉",
    "Reinforced Lava Boiler": "强化岩浆锅炉",
    "Eye of Harmony": "武德之眼",
    "Deep Earth Heating Pump": "深地热泵",
    "Railcraft Boiler": "RC锅炉",
    "Railcraft Water Tank": "集水器",
    "Combustion Generator": "内燃发电机",
    "Semifluid Generator": "半流质发电机",
    "Acid Generator": "酸性发电机",
    "Rocket Fuel Generator": "火箭引擎 F-1A",
    "XL Turbo Steam Turbine": "特大蒸汽涡轮",
    "XL Turbo HP Steam Turbine": "特大高压蒸汽涡轮",
    "XL Turbo SC Steam Turbine": "特大超临界蒸汽涡轮",
    "XL Turbo Gas Turbine": "特大燃气涡轮",
    "XL Turbo Plasma Turbine": "特大等离子涡轮",
    "Tin": "锡",
    "Brass": "黄铜",
    "Electrum": "琥珀金",
    "Platinum": "铂",
    "Osmium": "锇",
    "Quantium": "量子合金",
    "Fluxed Electrum": "通流琥珀金",
    "Black Plutonium": "黑钚",
    "Item Pipe Casing": "物品管道外壳",
    " Item Pipe Casing": " 物品管道外壳",
}


def localize_handler_text(value: str) -> str | None:
    if value in POWER_NAMES:
        return POWER_NAMES[value]
    if value in SOLENOID_TIERS:
        return SOLENOID_TIERS[value]
    if value in COIL_LABELS:
        return COIL_LABELS[value]
    if value.endswith(" Coil Block"):
        base = value[:-len(" Coil Block")]
        if base in COIL_LABELS:
            return COIL_LABELS[base] + "线圈方块"
    if value == "Parallels per Tier":
        return "每等级并行数"
    import re
    m = re.fullmatch(r"(\d+) per Voltage Tier", value)
    if m:
        return f"每电压等级 {m.group(1)} 个"
    m = re.fullmatch(r"(\d+) Parallels per Voltage Tier", value)
    if m:
        return f"每电压等级 {m.group(1)} 并行"
    return None


def dump(path: Path, obj, **kwargs) -> None:
    text = json.dumps(obj, ensure_ascii=False, **kwargs)
    path.write_text(text, encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: data.py <src tree> <localized tree>")
        return 2
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    power = dst / "assets/gtnhplanner/power/power-planner-data.json"
    icons = dst / "assets/gtnhplanner/power/machine-icons.json"
    handlers = dst / "assets/gtnhplanner/machines/handlers.json"
    mcmod = dst / "mcmod.info"

    data = json.loads(power.read_text(encoding="utf-8"))
    seen = set()
    for ex in data.get("heatExchangers", []):
        old = ex.get("name")
        if old in RENAMES:
            ex["name"] = RENAMES[old]
            ex["id"] = CANONICAL[ex["name"]]  # compatibility slug, see README/REPORT
            seen.add(old)
    dump(power, data, indent=1)

    icon_data = json.loads(icons.read_text(encoding="utf-8"))
    machines = icon_data["machines"]
    aliases = {}
    for chinese, ident in CANONICAL.items():
        if ident in machines:
            aliases[chinese] = machines[ident]
    # The canonical ids are retained in machine-icons.json; Chinese aliases are
    # added only as the requested redundancy.
    for key, value in aliases.items():
        machines[key] = value
    dump(icons, icon_data, indent=1)

    raw = handlers.read_text(encoding="utf-8")
    hdata = json.loads(raw)
    replaced = 0

    def walk(node):
        nonlocal replaced
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("name", "label") and isinstance(v, str):
                    if v in RENAMES:
                        node[k] = RENAMES[v]
                        replaced += 1
                    elif k == "label" and v in MACHINE_LABELS:
                        node[k] = MACHINE_LABELS[v]
                        replaced += 1
                    else:
                        localized = localize_handler_text(v)
                        if localized is not None:
                            node[k] = localized
                            replaced += 1
                else:
                    walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(hdata)
    # Preserve handlers.json's compact single-line style.
    dump(handlers, hdata, separators=(",", ":"))

    print(f"power-planner-data.json: renamed {len(seen)} machines")
    print(f"machine-icons.json: added {len(aliases)} aliases")
    print(f"handlers.json: replaced {replaced} name/label values")
    # Forge's mod list / config entry uses this metadata name, not a class string.
    if mcmod.is_file():
        text = mcmod.read_text(encoding="utf-8")
        text = text.replace('"name": "GTNH Planner"', '"name": "GTNH 规划器"')
        mcmod.write_text(text, encoding="utf-8")
        print("mcmod.info: mod display name localized")
    return 0


def hash_id(name: str) -> str:
    h = 0
    for ch in name:
        h = (31 * h + ord(ch)) & 0xFFFFFFFF
    return format(h, "x")


if __name__ == "__main__":
    raise SystemExit(main())
