#!/usr/bin/env python3
import os
import json
import subprocess
import numpy as np
import soundfile as sf

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(PROJECT, "assets", "audio")
HEAD = 0.30
INTRA = 0.30
GAP = 0.55
TAIL = 1.20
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

samples = {}
sr = None
for lid, page, text in LINES:
    data, sr_i = sf.read(os.path.join(AUDIO, f"{lid}.wav"), dtype="float32", always_2d=False)
    if data.ndim > 1:
        data = data.mean(axis=1)
    if sr is None:
        sr = sr_i
    elif sr != sr_i:
        raise SystemExit(f"sample rate mismatch: {lid} {sr_i} != {sr}")
    samples[lid] = data.astype(np.float32)


def silence(seconds):
    return np.zeros(int(round(seconds * sr)), dtype=np.float32)


out = [silence(HEAD)]
lines_out = []
sentences_out = []
cursor = HEAD
speech_spans = []

for idx, (lid, page, text) in enumerate(LINES):
    start = cursor
    audio = samples[lid]
    speech_end = start + len(audio) / sr
    out.append(audio)
    cursor += len(audio) / sr
    if idx < len(LINES) - 1:
        if LINES[idx + 1][1] == page:
            gap = INTRA
        else:
            gap = GAP
        out.append(silence(gap))
        cursor += gap
    else:
        out.append(silence(TAIL))
        cursor += TAIL
    end = cursor
    lines_out.append({"id": lid, "start": round(start, 3), "end": round(end, 3), "page": page, "text": text})
    sentences_out.append({"id": f"S{idx+1:02d}", "start": round(start, 3), "end": round(end, 3), "page": page, "text": text})
    speech_spans.append((start, speech_end, text))

by_page = {}
for line in lines_out:
    by_page.setdefault(line["page"], []).append(line)
pages_out = [
    {"id": page, "start": min(x["start"] for x in lines), "end": max(x["end"] for x in lines)}
    for page, lines in by_page.items()
]

voice = np.concatenate(out).astype(np.float32)
sf.write(os.path.join(AUDIO, "voice.wav"), voice, sr)
timing = {
    "lines": lines_out,
    "sentences": sentences_out,
    "pages": pages_out,
    "total": round(len(voice) / sr, 3),
    "filmTotal": round(len(voice) / sr, 3),
}
with open(os.path.join(PROJECT, "timing.json"), "w", encoding="utf-8") as f:
    json.dump(timing, f, ensure_ascii=False, indent=2)

manifest = {
    "project": "teacher-ai-lesson-plan-v1",
    "provider": "edge-tts",
    "voice": "zh-CN-YunxiNeural",
    "lang": "zh-CN",
    "status": "audio_and_timestamps_complete",
    "source_mode": "合成",
    "lines": len(lines_out),
    "total": timing["total"],
}
with open(os.path.join(PROJECT, "audio-manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


with open(os.path.join(PROJECT, "captions.srt"), "w", encoding="utf-8") as f:
    for idx, (start, end, text) in enumerate(speech_spans, 1):
        f.write(f"{idx}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n\n")

print(json.dumps({"sr": sr, "total": timing["total"], "lines": lines_out}, ensure_ascii=False, indent=2))
