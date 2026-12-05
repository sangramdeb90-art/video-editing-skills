---
name: 115-reel-impact-camera-shake
description: "Skill 115: Short decaying camera shake (and a 4% zoom) on impacts: a slammed plate, a punchline, a bass hit. Use when the user says skill 115, 'reel-impact-camera-shake', or asks to camera shake, impact shake, screen shake."
id: "115"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["camera shake", "impact shake", "screen shake"]
---

# 115 · Reel Impact Camera Shake

**short-form reel (9:16)** · motion · pipeline stage 76 · output: video

## Purpose & visual effect
Short decaying camera shake (and a 4% zoom) on impacts: a slammed plate, a punchline, a bass hit.

## When to use
Impacts, emphasis words, drops.

## When to skip
Calm content; more than once every few seconds.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_115.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times/words joined with | (required) |
| `amount` | `18` | shake in px at 1080p |
| `dur` | `0.35` | shake length (s) |
| `freq` | `38` | shake speed |

## Quick prompt usage
- By number: "Apply skill 115"
- With overrides: "Apply skill 115 with at="
- Example: "Apply skill 115 with at=word:boom|7.2"
- In a recipe: "Edit this video using skills 004, 015, 115" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel

