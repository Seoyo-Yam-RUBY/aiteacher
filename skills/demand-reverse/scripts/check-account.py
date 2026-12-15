#!/usr/bin/env python3
"""准入校验：A 技术门 + B 研究门 + 排除项。

用法:
  python3 check-account.py --input cand.json --mode track|retro [--thresholds ...]

输入:
  {"account": {"user_id","nickname","followers","notes_total","max_comments_one_note",
               "has_media","original_ratio","recent_90d_notes","is_brand","is_matrix",
               "bio_has_person","has_commercial_signal"}}
"""
import argparse
import json
import sys
from pathlib import Path

DEFAULT_TH = Path(__file__).resolve().parent.parent / "assets" / "thresholds.json"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check(acc, mode, th):
    adm = th["admission"]
    fails, needs_human = [], []

    def req(rule, cond, msg):
        if cond:
            return
        fails.append({"rule": rule, "msg": msg})

    req("A1", bool(acc.get("user_id")), "缺少 user_id")
    req("A2", int(acc.get("notes_total") or 0) >= adm["min_public_notes"], "公开笔记为 0")
    req("A4", int(acc.get("max_comments_one_note") or 0) >= adm["min_comments_one_note"],
        "单篇最高评论 < %d，无需求证据来源" % adm["min_comments_one_note"])
    req("A5", acc.get("has_media") is True, "视频直链/原图不可得")
    req("B0", int(acc.get("notes_total") or 0) >= adm["min_notes_for_baseline"],
        "笔记数 < %d，基线不稳" % adm["min_notes_for_baseline"])
    req("B3", int(acc.get("recent_90d_notes") or 0) >= adm["min_recent_90d_notes"],
        "近 90 天笔记 < %d，疑似僵尸号" % adm["min_recent_90d_notes"])
    req("B4", float(acc.get("original_ratio") or 0) >= adm["min_original_ratio"],
        "原创占比 < %.0f%%" % (adm["min_original_ratio"] * 100))
    req("B5", acc.get("is_brand") is not True, "品牌/机构/门店号")
    req("B5p", acc.get("bio_has_person") is True, "简介无真人痕迹")
    req("B6", acc.get("is_matrix") is not True, "矩阵号嫌疑")
    req("B7", acc.get("has_commercial_signal") is True, "无商业化信号，反推无落点")

    followers = int(acc.get("followers") or 0)
    if mode == "track":
        req("B2", adm["follow_min_followers"] <= followers < adm["follow_max_followers"],
            "粉丝 %d 不在 1k–10w 带" % followers)
    else:
        req("B2", followers >= th["target"]["super_individual_followers"],
            "回溯模式要求粉丝 >= 1w")

    for k in ("followers", "notes_total", "recent_90d_notes", "original_ratio",
              "max_comments_one_note", "has_media", "bio_has_person",
              "has_commercial_signal", "is_brand", "is_matrix"):
        if acc.get(k) is None:
            needs_human.append(k)

    return {"schema": "demand-reverse/admission@1", "mode": mode,
            "pass": not fails, "failures": fails, "needs_human": needs_human,
            "user_id": acc.get("user_id")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--mode", choices=["track", "retro"], default="track")
    ap.add_argument("--thresholds", default=str(DEFAULT_TH))
    a = ap.parse_args()
    th = load(a.thresholds)
    data = load(a.input)
    res = check(data.get("account", data), a.mode, th)
    json.dump(res, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
