---
name: 140-reel-sfx-bass-boom-sub-drop
description: "Skill 140: A deep cinematic sub-bass boom (felt on phones with good speakers/headphones) on the hook, a reveal or the beat drop. Use when the user says skill 140, 'reel-sfx-bass-boom-sub-drop', or asks to bass boom, sub drop, boom sound, impact sound."
id: "140"
category: reel
roll_type: sound
dependencies: ["ffmpeg"]
trigger_keywords: ["bass boom", "sub drop", "boom sound", "impact sound"]
---

# 140 · Reel Sfx Bass Boom Sub Drop

**short-form reel (9:16)** · sound · pipeline stage 91 · output: video

## Purpose & visual effect
A deep cinematic sub-bass boom (felt on phones with good speakers/headphones) on the hook, a reveal or the beat drop.

## When to use
Hooks (with 107), reveals, title slams, transformations.

## When to skip
Every few seconds (fatigue).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_140.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `0.25` | times/words joined with | |
| `level_db` | `-14.0` | boom level dB |

## Quick prompt usage
- By number: "Apply skill 140"
- With overrides: "Apply skill 140 with at=0.25"
- Example: "Apply skill 140 with at=word:result"
- In a recipe: "Edit this video using skills 004, 015, 140" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel

