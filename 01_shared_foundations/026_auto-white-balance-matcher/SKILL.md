---
name: 026-auto-white-balance-matcher
description: "Skill 026: Matches colour temperature/tint between cameras (Sony vs DJI vs phone): measures the average colour of a reference clip and shifts this clip to match. Use when the user says skill 026, 'auto-white-balance-matcher', or asks to match colors, white balance, too yellow, too blue."
id: "026"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["match colors", "white balance", "too yellow", "too blue", "match cameras"]
---

# 026 · Auto White Balance Matcher

**shared foundation** · colour · pipeline stage 51 · output: video

## Purpose & visual effect
Matches colour temperature/tint between cameras (Sony vs DJI vs phone): measures the average colour of a reference clip and shifts this clip to match. Without a reference it neutralises the cast (grey-world).

## When to use
Multicam shoots, mixed indoor lighting, warm/cool shifts between clips.

## When to skip
Sunset/neon scenes where the cast is the mood.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_026.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `ref` | `` | reference clip to match (empty = neutralise) |
| `amount` | `0.8` | 0-1 how far to correct |

## Quick prompt usage
- By number: "Apply skill 026"
- With overrides: "Apply skill 026 with ref="
- Example: "Apply skill 026 with ref=sony_main.mp4"
- In a recipe: "Edit this video using skills 004, 015, 026" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

