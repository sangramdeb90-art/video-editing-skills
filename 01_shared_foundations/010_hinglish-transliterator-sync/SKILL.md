---
name: 010-hinglish-transliterator-sync
description: "Skill 010: Turns Hindi/Hinglish word timings into clean Roman-script Hinglish ('ye exercise aapke lats ko hit karti hai'), keeping English fitness/tech terms in proper English and every timing unchanged. Use when the user says skill 010, 'hinglish-transliterator-sync', or asks to hinglish captions, roman hindi, transliterate."
id: "010"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["hinglish captions", "roman hindi", "transliterate"]
---

# 010 · Hinglish Transliterator Sync

**shared foundation** · audio · pipeline stage 21 · output: file

## Purpose & visual effect
Turns Hindi/Hinglish word timings into clean Roman-script Hinglish ("ye exercise aapke lats ko hit karti hai"), keeping English fitness/tech terms in proper English and every timing unchanged.

## When to use
Hinglish reels/long-form for viewers who read Roman Hinglish (most Instagram audiences).

## When to skip
When you want Devanagari on screen (use 011) or pure English videos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_010.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `model` | `medium` | whisper model if a transcript is still needed |
| `terms` | `` | extra spellings word=Replacement joined with | |

## Quick prompt usage
- By number: "Apply skill 010"
- With overrides: "Apply skill 010 with model=medium"
- Example: "Apply skill 010 with terms=lats=LATS|rdl=RDL"
- In a recipe: "Edit this video using skills 004, 010, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Car Review & Telemetry Reel, Format 1 · Mono Gold Depth (B&W + 3D text behind you), Long Video -> Shorts

