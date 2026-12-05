---
name: 108-reel-pattern-interrupt-4sec-engine
description: "Skill 108: Changes the frame every ~4 s (hard punch-in / punch-out cuts between 100-122%, snapped to sentence starts) with a soft pop, so the viewer's attention resets. Use when the user says skill 108, 'reel-pattern-interrupt-4sec-engine', or asks to pattern interrupt, keep attention, reset attention, every 4 seconds."
id: "108"
category: reel
roll_type: hook
dependencies: ["ffmpeg"]
trigger_keywords: ["pattern interrupt", "keep attention", "reset attention", "every 4 seconds"]
---

# 108 · Reel Pattern Interrupt 4Sec Engine

**short-form reel (9:16)** · hook · pipeline stage 63 · output: video

## Purpose & visual effect
Changes the frame every ~4 s (hard punch-in / punch-out cuts between 100-122%, snapped to sentence starts) with a soft pop, so the viewer's attention resets.

## When to use
Talking reels longer than ~12 s with few cuts.

## When to skip
Reels already full of B-roll and graphics.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_108.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `every` | `4.0` | seconds between interrupts |
| `zooms` | `1.0|1.15|1.07|1.22` | zoom levels cycled |
| `sfx` | `True` | pop on each change |
| `sfx_db` | `-26.0` | SFX level |

## Quick prompt usage
- By number: "Apply skill 108"
- With overrides: "Apply skill 108 with every=4.0"
- Example: "Apply skill 108 with every=3"
- In a recipe: "Edit this video using skills 004, 015, 108" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched)

