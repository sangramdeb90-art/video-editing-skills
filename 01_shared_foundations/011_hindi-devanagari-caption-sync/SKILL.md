---
name: 011-hindi-devanagari-caption-sync
description: "Skill 011: Native Devanagari word timings: Hindi words in Devanagari, English words in English ('ये exercise आपके lats को hit करती है'). Use when the user says skill 011, 'hindi-devanagari-caption-sync', or asks to devanagari, hindi captions, hindi script."
id: "011"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["devanagari", "hindi captions", "hindi script"]
---

# 011 · Hindi Devanagari Caption Sync

**shared foundation** · audio · pipeline stage 21 · output: file

## Purpose & visual effect
Native Devanagari word timings: Hindi words in Devanagari, English words in English ("ये exercise आपके lats को hit करती है").

## When to use
Hindi-first audiences; when the brief says Hindi in Devanagari, English in English.

## When to skip
Roman-script audiences (use 010).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_011.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `model` | `medium` | whisper model if a transcript is still needed |

## Quick prompt usage
- By number: "Apply skill 011"
- With overrides: "Apply skill 011 with model=medium"
- Example: "Apply skill 011"
- In a recipe: "Edit this video using skills 004, 011, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

