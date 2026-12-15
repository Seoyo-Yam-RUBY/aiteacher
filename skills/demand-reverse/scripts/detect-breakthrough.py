#!/usr/bin/env python3
"""内容越阶检测：笔记互动 -> 基线 -> 触发 -> 维持 -> 窗口 + 爆款数。

用法:
  python3 detect-breakthrough.py --input notes.json [--thresholds thresholds.json]

输入:
  {"user_id": "...", "notes": [{"note_id": "...", "create_time": 1728000000,
                                 "likes": 120, "collects": 40, "comments": 12}, ...]}
create_time 为 Unix 秒；也接受 ISO8601 字符串。
"""
import argparse
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_TH = Path(__file__).resolve().parent.parent / "assets" / "thresholds.json"
DAY = 86400


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def to_ts(v):
    if isinstance(v, (int, float)):
        return float(v)
    return datetime.fromisoformat(v).timestamp()


def eng(n):
    return n.get("likes", 0) + n.get("collects", 0) + n.get("comments", 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--thresholds", default=str(DEFAULT_TH))
    a = ap.parse_args()
    th = load(a.thresholds)["breakthrough"]
    data = load(a.input)
    notes = sorted(data.get("notes", []), key=lambda n: to_ts(n["create_time"]))
    out = {"schema": "demand-reverse/breakthrough@1", "user_id": data.get("user_id"),
           "notes_total": len(notes), "state": "none", "baseline": None,
           "trigger_note_ids": [], "trigger_ratio": None, "window": None,
           "sustain": None, "hits": 0}

    if len(notes) < th["min_notes_total"]:
        out["state"] = "insufficient"
        out["reason"] = "笔记数 %d < %d，基线不稳" % (len(notes), th["min_notes_total"])
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return

    m0 = statistics.median(eng(n) for n in notes[:th["baseline_notes"]])
    if m0 <= 0:
        m0 = 1.0
    out["baseline"] = round(float(m0), 2)

    trig = None
    hi, hc = th["high_ratio"], th["high_ratio_count"]
    tr, tc = th["trigger_ratio"], th["trigger_consecutive"]
    for i in range(len(notes) - tc + 1):
        if all(eng(notes[i + k]) >= tr * m0 for k in range(tc)):
            trig = (i, tc)
            break
        if i + hc - 1 < len(notes) and all(eng(notes[i + k]) >= hi * m0 for k in range(hc)):
            trig = (i, hc)
            break

    if trig is None:
        out["reason"] = "未出现 ≥%.0fx 连续 %d 条（或 ≥%.0fx 连续 %d 条）" % (tr, tc, hi, hc)
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return

    i, k = trig
    last = i + k - 1
    t_last = to_ts(notes[last]["create_time"])
    sustain = [n for n in notes
               if t_last < to_ts(n["create_time"]) <= t_last + th["sustain_days"] * DAY]
    med = statistics.median(eng(n) for n in sustain) if sustain else 0
    ok = len(sustain) >= th["sustain_min_notes"] and med >= th["sustain_ratio"] * m0

    out["trigger_note_ids"] = [notes[j]["note_id"] for j in range(i, last + 1)]
    out["trigger_ratio"] = round(min(eng(notes[j]) for j in range(i, last + 1)) / m0, 2)
    out["window"] = {
        "start": datetime.fromtimestamp(to_ts(notes[i]["create_time"]) - th["pre_buffer_days"] * DAY).isoformat(),
        "end": datetime.fromtimestamp(t_last + th["post_buffer_days"] * DAY).isoformat(),
    }
    out["sustain"] = {"notes": len(sustain), "median": round(float(med), 2), "ok": ok}
    out["hits"] = sum(1 for n in notes
                      if to_ts(n["create_time"]) > to_ts(notes[i]["create_time"])
                      and eng(n) >= th["hit_ratio"] * m0)
    out["state"] = "breakthrough" if ok else "single_hit"
    if not ok:
        out["reason"] = "触发后未维持（新增 %d 条，中位 %.0f < %.0fx 基线）" % (
            len(sustain), med, th["sustain_ratio"])

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
