#!/usr/bin/env python3
import os
import shutil
import subprocess
import sys

PROJECT = "/home/seoyo/deepseek-harness/default-workspace/teacher-ai-lesson-plan-v1"
AUDIO = os.path.join(PROJECT, "assets", "audio")
os.makedirs(AUDIO, exist_ok=True)
EDGE_TTS = shutil.which("edge-tts") or "/home/seoyo/.local/bin/edge-tts"
VOICE = "zh-CN-YunxiNeural"

LINES = [
    ("L001", "P01", "班主任的备课时间，常被班级事务切碎。"),
    ("L002", "P02", "AI 写的教案，为什么总像模板？"),
    ("L003", "P03", "把课标、教材、学情一起给它，教案才对得上你的班。"),
    ("L004", "P04", "AI 搭骨架，老师定重点，教案才真正省时间。"),
]


def run(cmd):
    r = subprocess.run(cmd, cwd=PROJECT, text=True, capture_output=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        sys.exit(r.returncode)
    return r


for lid, page, text in LINES:
    mp3 = os.path.join(AUDIO, f"{lid}.mp3")
    wav = os.path.join(AUDIO, f"{lid}.wav")
    print("TTS", lid, page, VOICE)
    run([EDGE_TTS, "--voice", VOICE, "--text", text, "--write-media", mp3])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "24000", "-ac", "1", wav])
    os.remove(mp3)
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", wav],
        text=True,
    ).strip()
    print(lid, page, dur, text)
