#!/usr/bin/env python3
"""把假设卡渲染成 Markdown 报告（事实/推断分栏）。

用法:
  python3 render-report.py --input report.json --out report.md

输入:
  {"title","generated_at","scope","accounts":[...],"hypotheses":[...],
   "rejected":[...],"limitations":[...]}
"""
import argparse
import json
import sys


def line(s=""):
    return s


def render(d):
    L = []
    L.append("# %s" % d.get("title", "需求反推报告"))
    L.append("")
    L.append("> 生成：%s ｜ 范围：%s" % (d.get("generated_at", "-"), d.get("scope", "-")))
    L.append("")
    L.append("## 一、样本与方法")
    L.append("")
    L.append("| 账号 | 池位 | 状态 | 粉丝 | 越阶幅度 | 爆款数 |")
    L.append("|---|---|---|---|---|---|")
    for a in d.get("accounts", []):
        L.append("| %s | %s | %s | %s | %s | %s |" % (
            a.get("nickname", "-"), a.get("pool", "-"), a.get("state", "-"),
            a.get("followers", "-"), a.get("trigger_ratio", "-"), a.get("hits", 0)))
    L.append("")
    L.append("方法：回溯轨用笔记互动测**内容越阶**；跟进轨用快照差值测**涨粉速度**。两者不可互证。")
    L.append("")

    L.append("## 二、需求假设（推断）")
    for h in d.get("hypotheses", []):
        L.append("")
        L.append("### %s｜%s（置信度：%s）" % (h.get("id", "-"), h.get("statement", ""), h.get("confidence", "-")))
        L.append("")
        L.append("- 人群：%s" % h.get("persona", "-"))
        L.append("- 场景：%s" % h.get("scenario", "-"))
        L.append("- 痛点：%s" % h.get("pain", "-"))
        L.append("- 交付物：%s" % h.get("deliverable", "-"))
        L.append("- 置信度理由：%s" % h.get("confidence_reason", "-"))
        L.append("")
        L.append("**证据**")
        L.append("")
        for e in h.get("evidences", []):
            L.append("- `%s` %s（来源 `%s`，%s）" % (
                e.get("id", "-"), e.get("quote", ""), e.get("source_id", "-"),
                "独立" if e.get("independent") else "同源"))
        L.append("")
        L.append("**反例**：%s" % h.get("counterexample", "-"))
        L.append("")
        alts = "、".join(h.get("alt_solutions") or []) or "-"
        L.append("**替代方案**：%s" % alts)
        L.append("")
        L.append("**验证动作**：")
        for v in h.get("validation") or []:
            L.append("- %s" % v)

    if d.get("rejected"):
        L.append("")
        L.append("## 三、被否掉的假设")
        for r in d["rejected"]:
            L.append("- %s（原因：%s）" % (r.get("statement", "-"), r.get("reason", "-")))

    L.append("")
    L.append("## 四、局限与待验证")
    for x in d.get("limitations") or [
            "回溯轨测不到涨粉速度（平台不提供粉丝历史）。",
            "互动为累计值，存在累计偏置，越阶幅度偏保守。"]:
        L.append("- %s" % x)
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        d = json.load(f)
    md = render(d)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(md)
    sys.stdout.write("wrote %s (%d bytes)\n" % (a.out, len(md.encode("utf-8"))))


if __name__ == "__main__":
    main()
