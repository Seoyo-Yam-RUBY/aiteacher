#!/usr/bin/env python3
import os
import subprocess
import sys

PROJECT = "/home/seoyo/deepseek-harness/default-workspace/teacher-ai-lesson-plan-v1"
AUDIO = os.path.join(PROJECT, "assets", "audio")
os.makedirs(AUDIO, exist_ok=True)
NODE_BIN = "/tmp/node-v22.24.0-linux-x64/bin"
ENV = os.environ.copy()
ENV["PATH"] = NODE_BIN + ":" + ENV.get("PATH", "")
ENV["HYPERFRAMES_PYTHON"] = "/usr/bin/python3"

LINES = [
    ("L001", "P01", "班主任的备课时间，常被班级事务切碎。"),
    ("L002", "P02", "AI 写的教案，为什么总像模板？"),
    ("L003", "P03", "把课标、教材、学情一起给它，教案才对得上你的班。"),
    ("L004", "P04", "AI 搭骨架，老师定重点，教案才真正省时间。"),
]


def run(cmd):
    r = subprocess.run(cmd, cwd=PROJECT, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        sys.exit(r.returncode)
    return r


for lid, page, text in LINES:
    out = os.path.join(AUDIO, f"{lid}.wav")
    if not os.path.exists(out):
        cmd = ["npx", "--yes", "hyperframes@0.10.44", "tts", text, "--voice", "zf_xiaobei", "--lang", "zh", "-o", out]
        print("TTS", lid, page)
        run(cmd)
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", out],
        text=True,
    ).strip()
    print(lid, page, dur, text)
