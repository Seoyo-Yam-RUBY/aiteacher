#!/usr/bin/env python3
import os
import shutil
import subprocess
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(PROJECT, "assets", "audio")
os.makedirs(AUDIO, exist_ok=True)
EDGE_TTS = shutil.which("edge-tts") or "/home/seoyo/.local/bin/edge-tts"
VOICE = "zh-CN-YunxiNeural"

LINES = [
    ("L001", "P01", "AI 写的教案，为什么总像模板？"),
    ("L002", "P01", "因为你没给它看过你写的教案。"),
    ("L003", "P02", "把你写过的教案喂给它。"),
    ("L004", "P02", "它会沉淀出你的写作风格、模板和结构框架。"),
    ("L005", "P03", "再给它新课程设计。"),
    ("L006", "P03", "它就在你的框架里，生成新课程设计下的内容。"),
    ("L007", "P04", "这样写出来，还是你的教案吗？"),
    ("L008", "P04", "是。框架是你的，内容是新课程设计的。"),
    ("L009", "P05", "那你还需要自己写吗？"),
    ("L010", "P05", "不用自己写。AI 学你的风格，用你的框架，写新课程的教案。"),
    ("L011", "P06", "想要这个工具？"),
    ("L012", "P06", "关注我，发给你这个工具。立刻生成一份属于自己的教案模板和结构框架。"),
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
