#!/usr/bin/env bash
# demand-reverse 自测：全部脚本的 fixture 断言。exit 0 = 全过。
set -uo pipefail
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
PASS=0; FAIL=0
ok(){ echo "  PASS  $1"; PASS=$((PASS+1)); }
ko(){ echo "  FAIL  $1"; FAIL=$((FAIL+1)); }
has(){ echo "$1" | grep -q "$2"; }

echo "== detect-ramp =="
cat > "$TMP/accel.json" <<'JSON'
{"account":{"user_id":"u1","followers":1215,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1050},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1102},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1157},
              {"ts":"2026-12-13T10:00:00+08:00","followers":1215}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/accel.json")
has "$OUT" '"state": "accelerate"' && ok "accelerate" || ko "accelerate"
has "$OUT" '"pool": "follow"' && ok "accelerate pool" || ko "accelerate pool"

cat > "$TMP/ramp.json" <<'JSON'
{"account":{"user_id":"u2","followers":1077,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1025},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1051},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1077}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/ramp.json")
has "$OUT" '"state": "ramp"' && ok "ramp" || ko "ramp"
has "$OUT" '"confidence": "high"' && ok "ramp high" || ko "ramp high"

cat > "$TMP/obs.json" <<'JSON'
{"account":{"user_id":"u3","followers":1018,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1009},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1018}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/obs.json")
has "$OUT" '"state": "observe"' && ok "observe" || ko "observe"
has "$OUT" '"pool": "observe"' && ok "observe pool" || ko "observe pool"

cat > "$TMP/stag.json" <<'JSON'
{"account":{"user_id":"u4","followers":1005,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1001},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1002},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1003},
              {"ts":"2026-12-13T10:00:00+08:00","followers":1004},
              {"ts":"2026-12-16T10:00:00+08:00","followers":1005}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/stag.json")
has "$OUT" '"state": "stagnant"' && ok "stagnant" || ko "stagnant"
has "$OUT" '"pool": "none"' && ok "stagnant pool" || ko "stagnant pool"

cat > "$TMP/anom.json" <<'JSON'
{"account":{"user_id":"u5","followers":1250,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1250}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/anom.json")
has "$OUT" '"state": "anomaly"' && ok "anomaly" || ko "anomaly"

cat > "$TMP/grad.json" <<'JSON'
{"account":{"user_id":"u6","followers":12000,"hits":12},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":11000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":12000}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/grad.json")
has "$OUT" '"state": "graduated"' && ok "graduated" || ko "graduated"

cat > "$TMP/ins.json" <<'JSON'
{"account":{"user_id":"u7","followers":1000,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/ins.json")
has "$OUT" '"state": "insufficient"' && ok "insufficient" || ko "insufficient"

echo "== detect-ramp: 异常/早信号口径 =="
cat > "$TMP/sust25.json" <<'JSON'
{"account":{"user_id":"u8","followers":1331,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1100},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1210},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1331}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/sust25.json")
has "$OUT" '"state": "accelerate"' && ok "sustained spike -> accelerate" || ko "sustained spike -> accelerate"
has "$OUT" '"needs_human": true' && ok "sustained spike -> needs_human" || ko "sustained spike -> needs_human"
has "$OUT" '"confidence": "low"' && ok "sustained spike -> low" || ko "sustained spike -> low"

cat > "$TMP/aged.json" <<'JSON'
{"account":{"user_id":"u9","followers":1103,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1100},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1101},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1102},
              {"ts":"2026-12-13T10:00:00+08:00","followers":1103}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/aged.json")
has "$OUT" '"state": "stagnant"' && ok "aged spike -> stagnant" || ko "aged spike -> stagnant"

cat > "$TMP/spike3.json" <<'JSON'
{"account":{"user_id":"u10","followers":1102,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1100},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1101},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1102}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/spike3.json")
has "$OUT" '"state": "anomaly"' && ok "spike without sustain -> anomaly" || ko "spike without sustain -> anomaly"

cat > "$TMP/dip.json" <<'JSON'
{"account":{"user_id":"u11","followers":1081,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1026},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1030},
              {"ts":"2026-12-10T10:00:00+08:00","followers":1054},
              {"ts":"2026-12-13T10:00:00+08:00","followers":1081}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/dip.json")
has "$OUT" '"state": "ramp"' && ok "dip -> ramp (median)" || ko "dip -> ramp (median)"
has "$OUT" '"confidence": "low"' && ok "dip -> low" || ko "dip -> low"
has "$OUT" "2/3" && ok "dip reason counts windows" || ko "dip reason counts windows"

cat > "$TMP/early2.json" <<'JSON'
{"account":{"user_id":"u12","followers":1051,"hits":0},
 "snapshots":[{"ts":"2026-12-01T10:00:00+08:00","followers":1000},
              {"ts":"2026-12-04T10:00:00+08:00","followers":1025},
              {"ts":"2026-12-07T10:00:00+08:00","followers":1051}]}
JSON
OUT=$(python3 scripts/detect-ramp.py --input "$TMP/early2.json")
has "$OUT" '"state": "ramp"' && ok "2 windows -> ramp" || ko "2 windows -> ramp"
has "$OUT" '"confidence": "low"' && ok "2 windows -> low (early)" || ko "2 windows -> low (early)"

echo "== detect-breakthrough =="
python3 - "$TMP/bk.json" "$TMP/single.json" <<'PY'
import json, sys
t0 = 1735689600; d = 86400
def build(sustain=True):
    notes = []
    for i in range(12):
        notes.append({"note_id": "n%02d" % i, "create_time": t0 + i*3*d,
                      "likes": 60, "collects": 30, "comments": 10})
    for i in range(3):
        notes.append({"note_id": "t%d" % i, "create_time": t0 + (12+i)*3*d,
                      "likes": 400, "collects": 150, "comments": 50})
    last = t0 + 14*3*d
    if sustain:
        for i in range(5):
            notes.append({"note_id": "s%d" % i, "create_time": last + (i+1)*5*d,
                          "likes": 300, "collects": 150, "comments": 50})
    else:
        for i in range(5):
            notes.append({"note_id": "f%d" % i, "create_time": last + (i+1)*3*d,
                          "likes": 90, "collects": 40, "comments": 20})
        notes.append({"note_id": "late", "create_time": last + 60*d,
                      "likes": 120, "collects": 50, "comments": 30})
    return {"user_id": "u1", "notes": notes}
json.dump(build(True), open(sys.argv[1], "w"))
json.dump(build(False), open(sys.argv[2], "w"))
PY
OUT=$(python3 scripts/detect-breakthrough.py --input "$TMP/bk.json")
has "$OUT" '"state": "breakthrough"' && ok "breakthrough" || ko "breakthrough"
has "$OUT" '"hits": 7' && ok "hits=7" || ko "hits=7"
has "$OUT" '"baseline": 100.0' && ok "baseline=100" || ko "baseline=100"
OUT=$(python3 scripts/detect-breakthrough.py --input "$TMP/single.json")
has "$OUT" '"state": "single_hit"' && ok "single_hit" || ko "single_hit"

echo "== check-account =="
cat > "$TMP/acc_ok.json" <<'JSON'
{"account":{"user_id":"u1","nickname":"小张","followers":5000,"notes_total":40,
 "max_comments_one_note":30,"has_media":true,"original_ratio":0.9,
 "recent_90d_notes":12,"is_brand":false,"is_matrix":false,
 "bio_has_person":true,"has_commercial_signal":true}}
JSON
if python3 scripts/check-account.py --input "$TMP/acc_ok.json" --mode track > "$TMP/o.json"; then
  ok "admit pass"
else
  ko "admit pass"
fi
cat > "$TMP/acc_bad.json" <<'JSON'
{"account":{"user_id":"u2","followers":5000,"notes_total":40,
 "max_comments_one_note":3,"has_media":true,"original_ratio":0.9,
 "recent_90d_notes":12,"is_brand":false,"is_matrix":false,
 "bio_has_person":true,"has_commercial_signal":true}}
JSON
if python3 scripts/check-account.py --input "$TMP/acc_bad.json" --mode track > "$TMP/o2.json"; then
  ko "admit A4 reject"
else
  has "$(cat "$TMP/o2.json")" '"rule": "A4"' && ok "admit A4 reject" || ko "admit A4 reject"
fi

echo "== check-evidence =="
cat > "$TMP/hyp_ok.json" <<'JSON'
{"hypotheses":[{"id":"hyp_01","statement":"s","persona":"p","scenario":"sc","pain":"pa",
 "deliverable":"d","confidence":"mid","confidence_reason":"r",
 "counterexample":"有替代","validation":["访谈","观察"],
 "evidences":[{"id":"e1","source_id":"n1","quote":"q1","independent":true,"source_account":"a1"},
              {"id":"e2","source_id":"n2","quote":"q2","independent":true,"source_account":"a2"},
              {"id":"e3","source_id":"n3","quote":"q3","independent":false,"source_account":"a1"}]}]}
JSON
if python3 scripts/check-evidence.py --input "$TMP/hyp_ok.json" > /dev/null; then
  ok "evidence pass"
else
  ko "evidence pass"
fi
cat > "$TMP/hyp_bad.json" <<'JSON'
{"hypotheses":[{"id":"hyp_02","statement":"s","persona":"p","scenario":"sc","pain":"pa",
 "deliverable":"d","confidence":"high","counterexample":"无","validation":["访谈"],
 "evidences":[{"id":"e1","source_id":"n1","quote":"q1","independent":true}]}]}
JSON
if python3 scripts/check-evidence.py --input "$TMP/hyp_bad.json" > /dev/null; then
  ko "evidence reject"
else
  ok "evidence reject"
fi

echo "== render-report =="
cat > "$TMP/rep.json" <<'JSON'
{"title":"测试报告","generated_at":"2026-12-09","scope":"unit",
 "accounts":[{"nickname":"小张","pool":"follow","state":"ramp","followers":1470,"trigger_ratio":6.4,"hits":4}],
 "hypotheses":[{"id":"hyp_01","statement":"一句话假设","persona":"p","scenario":"sc","pain":"pa",
  "deliverable":"d","confidence":"mid","confidence_reason":"r","counterexample":"反例",
  "alt_solutions":["替代"],"validation":["访谈"],
  "evidences":[{"id":"e1","quote":"原文","source_id":"n1","independent":true}]}],
 "rejected":[{"statement":"被否假设","reason":"证据不足"}],"limitations":["回溯测不到涨粉速度"]}
JSON
python3 scripts/render-report.py --input "$TMP/rep.json" --out "$TMP/report.md" > /dev/null
grep -q "# 测试报告" "$TMP/report.md" && ok "report title" || ko "report title"
grep -q "内容越阶" "$TMP/report.md" && ok "report method" || ko "report method"
grep -q "被否假设" "$TMP/report.md" && ok "report rejected" || ko "report rejected"

echo
echo "RESULT: PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ] || exit 1
