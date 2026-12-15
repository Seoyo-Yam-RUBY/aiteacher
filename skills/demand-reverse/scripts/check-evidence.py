#!/usr/bin/env python3
"""证据充分性校验（gate-evidence 的机械部分）。

用法:
  python3 check-evidence.py --input hyp.json

输入（二选一）:
  {"hypotheses": [ {...}, ... ]}
  {...单张假设卡...}

假设卡必备: statement/persona/scenario/pain/deliverable/counterexample/confidence/validation
证据必备: evidences: [{"id","source_id","quote","independent"(可选),"source_account"(可选)}]
"""
import argparse
import json
import sys

REQUIRED = ["statement", "persona", "scenario", "pain", "deliverable",
            "counterexample", "confidence", "validation"]
CONF = {"high", "mid", "low"}


def check_one(h):
    errs = []
    for k in REQUIRED:
        if not h.get(k):
            errs.append("缺字段 %s" % k)
    if h.get("confidence") not in CONF:
        errs.append("confidence 非 high/mid/low")
    ce = str(h.get("counterexample") or "").strip()
    if ce in ("", "无", "没有反例", "none", "None"):
        errs.append("反例为空或写「无」")

    ev = h.get("evidences") or []
    if len(ev) < 3:
        errs.append("证据 %d 条 < 3" % len(ev))
    indep = [e for e in ev if e.get("independent") is True]
    if len(indep) < 2:
        errs.append("独立证据 %d 条 < 2" % len(indep))
    for e in ev:
        if not e.get("source_id"):
            errs.append("证据 %s 缺 source_id" % e.get("id"))
        if not e.get("quote"):
            errs.append("证据 %s 缺 quote" % e.get("id"))

    if h.get("confidence") == "high":
        accounts = {e.get("source_account") for e in ev if e.get("source_account")}
        if len(accounts) < 2:
            errs.append("置信度 high 但证据只来自 %d 个账号" % len(accounts))

    val = h.get("validation") or []
    if len(val) < 2:
        errs.append("验证动作 %d 条 < 2（需证实 + 证伪）" % len(val))

    return {"id": h.get("id"), "pass": not errs, "errors": errs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        data = json.load(f)
    cards = data.get("hypotheses") if isinstance(data.get("hypotheses"), list) else [data]
    results = [check_one(c) for c in cards]
    out = {"schema": "demand-reverse/evidence-check@1",
           "pass": all(r["pass"] for r in results), "results": results}
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    sys.exit(0 if out["pass"] else 1)


if __name__ == "__main__":
    main()
