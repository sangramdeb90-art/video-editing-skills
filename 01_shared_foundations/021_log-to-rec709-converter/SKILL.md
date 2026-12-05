---
name: 021-log-to-rec709-converter
description: "Skill 021: Converts flat log footage (Sony S-Log3, DJI D-Log M) to natural Rec.709 contrast and colour. Use when the user says skill 021, 'log-to-rec709-converter', or asks to slog3, dlog, log footage, rec709."
id: "021"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["slog3", "dlog", "log footage", "rec709", "flat footage"]
---

# 021 · Log To Rec709 Converter

**shared foundation** · colour · pipeline stage 50 · output: video

## Purpose & visual effect
Converts flat log footage (Sony S-Log3, DJI D-Log M) to natural Rec.709 contrast and colour. Uses the camera maker's official .cube if you pass lut=, otherwise a built-in maths conversion.

## When to use
Any log footage, before every other grade.

## When to skip
Standard/HLG/Cine-like profiles (already Rec.709-ish).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_021.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `profile` | `slog3` | slog3 or dlogm |
| `lut` | `` | official conversion .cube (recommended when you have it) |
| `exposure` | `0.0` | exposure fix in stops (+0.5 for underexposed log) |
| `saturation` | `1.0` | colour amount |

## Quick prompt usage
- By number: "Apply skill 021"
- With overrides: "Apply skill 021 with profile=slog3"
- Example: "Apply skill 021 with profile=dlogm exposure=0.3"
- In a recipe: "Edit this video using skills 004, 015, 021" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel, YouTube Fitness / Car Deep-Dive (16:9)

