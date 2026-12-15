#!/usr/bin/env python3
"""起号判定：快照差值 -> 周化速率 -> 池位/状态。

用法:
  python3 detect-ramp.py --input acc.json [--thresholds thresholds.json]

输入:
  {"account": {"user_id": "...", "followers": 1470, "hits": 0},
   "snapshots": [{"ts": "2026-12-01T10:00:00+08:00", "followers": 1200}, ...]}
"""
import argparse
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_TH = Path(__file__).resolve().parent.parent / "assets" / "thresholds.json"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_ts(s):
    return datetime.fromisoformat(s)


def build_windows(snaps, week):
    out = []
    for a, b in zip(snaps, snaps[1:]):
        dt = (parse_ts(b["ts"]) - parse_ts(a["ts"])).total_seconds() / 86400.0
        if dt <= 0 or a["followers"] <= 0:
            continue
        r = (b["followers"] / a["followers"]) ** (week / dt) - 1
        gain = (b["followers"] - a["followers"]) * (week / dt)
        out.append({"dt_days": round(dt, 3), "r_week": round(r, 6), "gain_week": round(gain, 2)})
    return out


def classify(wins, followers, hits, th):
    t, r, s = th["target"], th["ramp"], th["snapshot"]
    reasons = []
    if len(wins) < 1:
        return {"state": "insufficient", "pool": "keep", "weekly_rate": None,
                "weekly_gain": None, "confidence": "none",
                "anomaly_suspect": False, "needs_human": False,
                "reasons": ["快照不足 2 条，无法差分"]}

    last = wins[-s["max_windows_for_median"]:]
    look = wins[-r["anomaly_lookback_windows"]:]
    rate = statistics.median(w["r_week"] for w in last)
    gain = statistics.median(w["gain_week"] for w in last)
    sw = r["signal_windows"]
    acc = r["accelerate_min_weekly_rate"]
    ramp = r["ramp_min_weekly_rate"]
    spike = any(w["r_week"] >= r["anomaly_single_window_rate"] for w in look)

    if followers >= t["super_individual_followers"] and hits >= t["graduation_hits"]:
        return {"state": "graduated", "pool": "none", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": "high",
                "anomaly_suspect": spike, "needs_human": False,
                "reasons": ["粉丝 %d >= %d 且爆款 %d >= %d" % (
                    followers, t["super_individual_followers"], hits, t["graduation_hits"])]}

    # 绝对增粉门槛按账号量级缩放；小号的兜底下限也走阈值，不写死
    if followers >= r["absolute_gain_min_followers"]:
        gain_min = r["absolute_min_weekly_gain"]
    else:
        gain_min = max(r["absolute_min_weekly_gain_small"],
                       r["relative_gain_floor"] * followers)

    accel_ok = (len(wins) >= sw
                and all(w["r_week"] >= acc for w in wins[-sw:])
                and gain >= gain_min)
    consec_ramp = (len(wins) >= sw
                   and all(w["r_week"] >= ramp for w in wins[-sw:]))

    if accel_ok:
        if spike:
            reasons.append("最近 %d 窗口出现周化 >= %.0f%%，但连续 %d 窗口 >= %.0f%%："
                           "先按 accelerate 判，需人工核对互动是否同步翻倍" % (
                               len(look), r["anomaly_single_window_rate"] * 100, sw, acc * 100))
            conf = "low"
        else:
            reasons.append("连续 %d 窗口 >= %.0f%% 且周均增粉 %.0f >= %.0f" % (
                sw, acc * 100, gain, gain_min))
            conf = "high"
        return {"state": "accelerate", "pool": "follow", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": conf,
                "anomaly_suspect": spike, "needs_human": spike, "reasons": reasons}

    if spike and (len(wins) < sw or rate < ramp or gain < gain_min):
        reasons.append("最近 %d 窗口出现周化 >= %.0f%%，但未形成连续 ramp/accelerate"
                       "（样本 %d 窗口）：疑似买粉/异常，待人工判" % (
                           len(look), r["anomaly_single_window_rate"] * 100, len(wins)))
        return {"state": "anomaly", "pool": "follow", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": "low",
                "anomaly_suspect": True, "needs_human": True, "reasons": reasons}

    if rate >= ramp and gain >= gain_min:
        if len(wins) < sw:
            reasons.append("仅 %d 个窗口（< %d），中位周化 %.2f%% >= %.0f%%：早信号" % (
                len(wins), sw, rate * 100, ramp * 100))
        elif not consec_ramp:
            hit = sum(1 for w in wins[-sw:] if w["r_week"] >= ramp)
            reasons.append("最近 %d 窗口未连续 >= %.0f%%（%d/%d 达标），中位周化 %.2f%%：低置信" % (
                sw, ramp * 100, hit, sw, rate * 100))
        else:
            reasons.append("连续 %d 窗口 >= %.0f%% 且周均增粉 %.0f >= %.0f" % (
                sw, ramp * 100, gain, gain_min))
        return {"state": "ramp", "pool": "follow", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2),
                "confidence": "low" if (spike or not consec_ramp) else "high",
                "anomaly_suspect": spike, "needs_human": spike, "reasons": reasons}

    if len(wins) >= r["stagnant_windows"] and all(
            w["r_week"] < ramp for w in wins[-r["stagnant_windows"]:]):
        reasons.append("连续 %d 窗口 < %.0f%%" % (r["stagnant_windows"], ramp * 100))
        return {"state": "stagnant", "pool": "none", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": "high",
                "anomaly_suspect": False, "needs_human": False, "reasons": reasons}

    if rate >= r["observe_min_weekly_rate"]:
        reasons.append("中位周化 %.2f%% 在观察带" % (rate * 100))
        return {"state": "observe", "pool": "observe", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": "mid",
                "anomaly_suspect": False, "needs_human": False, "reasons": reasons}

    if len(wins) < r["stagnant_windows"]:
        reasons.append("窗口数不足 %d，暂记 warming" % r["stagnant_windows"])
        return {"state": "warming", "pool": "observe", "weekly_rate": round(rate, 6),
                "weekly_gain": round(gain, 2), "confidence": "low",
                "anomaly_suspect": False, "needs_human": False, "reasons": reasons}

    reasons.append("中位周化 %.2f%% < %.0f%%" % (rate * 100, ramp * 100))
    return {"state": "stagnant", "pool": "none", "weekly_rate": round(rate, 6),
            "weekly_gain": round(gain, 2), "confidence": "mid",
            "anomaly_suspect": False, "needs_human": False, "reasons": reasons}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--thresholds", default=str(DEFAULT_TH))
    a = ap.parse_args()
    th = load(a.thresholds)
    data = load(a.input)
    acc = data.get("account", {})
    snaps = sorted(data.get("snapshots", []), key=lambda x: x["ts"])
    wins = build_windows(snaps, th["snapshot"]["week_basis_days"])
    followers = acc.get("followers") or (snaps[-1]["followers"] if snaps else 0)
    hits = int(acc.get("hits", 0))
    res = classify(wins, followers, hits, th)
    res.update({"schema": "demand-reverse/ramp@1", "user_id": acc.get("user_id"),
                "followers": followers, "hits": hits, "windows": wins})
    json.dump(res, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
