"""Timeline: scenes, durations and narration placement."""
from __future__ import annotations

import json
from pathlib import Path

TARGET_TOTAL = 60.0
VO_LEAD = 0.45          # narration enters this long after the scene starts
VO_TAIL = 1.45          # breathing room after narration ends
DESIGNED = {            # minimum length per scene
    "s1": 6.0, "s2": 7.0, "s3": 8.0, "s4": 8.5,
    "s5": 8.0, "s6": 7.5, "s7": 7.0, "s8": 8.0,
}
ORDER = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"]


def _vo() -> dict:
    p = Path("work/vo/timing.json")
    return json.loads(p.read_text(encoding="utf-8"))


def build() -> dict:
    vo = _vo()
    needed = {k: vo[k]["duration"] + VO_LEAD + VO_TAIL for k in ORDER}
    dur = {k: max(DESIGNED[k], needed[k]) for k in ORDER}
    total = sum(dur.values())
    # shave overshoot from the scene with the most slack, never below what the VO needs
    if total > TARGET_TOTAL:
        excess = total - TARGET_TOTAL
        for k in sorted(ORDER, key=lambda k: dur[k] - needed[k], reverse=True):
            slack = dur[k] - needed[k]
            cut = min(excess, slack)
            dur[k] -= cut
            excess -= cut
            if excess <= 1e-6:
                break
    scenes = []
    t = 0.0
    for k in ORDER:
        scenes.append({
            "id": k,
            "start": round(t, 3),
            "dur": round(dur[k], 3),
            "vo": vo[k]["text"],
            "vo_dur": vo[k]["duration"],
            "vo_start": round(t + VO_LEAD, 3),
        })
        t += dur[k]
    return {"scenes": scenes, "total": round(t, 3)}


if __name__ == "__main__":
    data = build()
    for s in data["scenes"]:
        print(f'{s["id"]}  {s["start"]:6.2f} -> {s["start"]+s["dur"]:6.2f}  '
              f'vo {s["vo_start"]:.2f}-{s["vo_start"]+s["vo_dur"]:.2f}  {s["vo"]}')
    print("total", data["total"])
