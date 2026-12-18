#!/usr/bin/env python3
import os
import json
import subprocess
import numpy as np
import soundfile as sf

PROJECT = "/home/seoyo/deepseek-harness/default-workspace/teacher-ai-lesson-plan-v1"
AUDIO = os.path.join(PROJECT, "assets", "audio")
HEAD = 0.30
GAP = 0.55
TAIL = 1.20
LINES = [
    ("L001", "P01", "班主任的备课时间，常被班级事务切碎。"),
    ("L002", "P02", "AI 写的教案，为什么总像模板？"),
    ("L003", "P03", "把课标、教材、学情一起给它，教案才对得上你的班。"),
    ("L004", "P04", "AI 搭骨架，老师定重点，教案才真正省时间。"),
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
pages_out = []
cursor = HEAD
speech_spans = []
for idx, (lid, page, text) in enumerate(LINES):
    start = cursor
    audio = samples[lid]
    speech_end = start + len(audio) / sr
    out.append(audio)
    cursor += len(audio) / sr
    if idx < len(LINES) - 1:
        out.append(silence(GAP))
        cursor += GAP
    else:
        out.append(silence(TAIL))
        cursor += TAIL
    end = cursor
    lines_out.append({"id": lid, "start": round(start, 3), "end": round(end, 3), "page": page, "text": text})
    sentences_out.append({"id": f"S{idx+1:02d}", "start": round(start, 3), "end": round(end, 3), "page": page, "text": text})
    pages_out.append({"id": page, "start": round(start, 3), "end": round(end, 3)})
    speech_spans.append((start, speech_end, text))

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
