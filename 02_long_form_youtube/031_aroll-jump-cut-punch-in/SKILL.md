---
name: 031-aroll-jump-cut-punch-in
description: "Skill 031: Hard punch-ins (108-115%) on key sentences, centred on the face, cutting back to the wide on the next sentence. Use when the user says skill 031, 'aroll-jump-cut-punch-in', or asks to punch in, jump cut zoom, zoom on key lines."
id: "031"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["punch in", "jump cut zoom", "zoom on key lines"]
---

# 031 · Aroll Jump Cut Punch In

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 61 · output: video

## Purpose & visual effect
Hard punch-ins (108-115%) on key sentences, centred on the face, cutting back to the wide on the next sentence. Hides jump cuts and adds rhythm.

## When to use
Talking-head long-form after silence/retake cuts; every 2nd or 3rd sentence, or on the sentences you name.

## When to skip
Footage that is already tight on the face (zooming further looks soft); 1080p sources need <= 112%.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_031.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `zoom` | `1.12` | punch-in scale (1.08-1.15) |
| `every` | `2` | punch every Nth sentence |
| `at` | `` | explicit times/words joined with | (overrides every) |
| `hold` | `0.0` | with at=: seconds to hold each punch (0 = to the end of the sentence) |

## Quick prompt usage
- By number: "Apply skill 031"
- With overrides: "Apply skill 031 with zoom=1.12"
- Example: "Apply skill 031 with zoom=1.15 every=3"
- In a recipe: "Edit this video using skills 004, 015, 031" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube

