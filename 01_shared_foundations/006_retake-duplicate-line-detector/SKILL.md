---
name: 006-retake-duplicate-line-detector
description: "Skill 006: Spots sentences you started, stopped and said again, and keeps only the LAST (usually cleanest) take. Use when the user says skill 006, 'retake-duplicate-line-detector', or asks to retakes, remove mistakes, keep best take, repeated lines."
id: "006"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["retakes", "remove mistakes", "keep best take", "repeated lines"]
---

# 006 · Retake Duplicate Line Detector

**shared foundation** · audio · pipeline stage 32 · output: video

## Purpose & visual effect
Spots sentences you started, stopped and said again, and keeps only the LAST (usually cleanest) take. Writes a retakes.json report you can review or edit before cutting.

## When to use
Unscripted long-form, any recording where you re-say lines.

## When to skip
Deliberate repetition (chants, emphasis, "3 sets, 3 sets!").

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_006.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `similarity` | `0.6` | how alike the starts must be (0-1) |
| `min_words` | `3` | shortest repeated start that counts |
| `dry_run` | `False` | only write retakes.json |

## Quick prompt usage
- By number: "Apply skill 006"
- With overrides: "Apply skill 006 with similarity=0.6"
- Example: "Apply skill 006 with dry_run=true, then 006 again"
- In a recipe: "Edit this video using skills 004, 006, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Car Review & Telemetry Reel, YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube, Format 1 · Mono Gold Depth (B&W + 3D text behind you), Long Video -> Shorts

