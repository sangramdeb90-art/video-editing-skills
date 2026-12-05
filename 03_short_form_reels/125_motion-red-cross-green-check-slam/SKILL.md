---
name: 125-motion-red-cross-green-check-slam
description: "Skill 125: A big red ✗ or green ✓ slams onto the screen (scale-down impact, tiny shake, stamp sound) to judge what you just said. Use when the user says skill 125, 'motion-red-cross-green-check-slam', or asks to red cross, green tick, check mark, wrong right."
id: "125"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["red cross", "green tick", "check mark", "wrong right"]
---

# 125 · Motion Red Cross Green Check Slam

**short-form reel (9:16)** · motion · pipeline stage 78 · output: video

## Purpose & visual effect
A big red ✗ or green ✓ slams onto the screen (scale-down impact, tiny shake, stamp sound) to judge what you just said.

## When to use
Do/don't, right/wrong form, myth/fact verdicts.

## When to skip
More than ~4 per reel.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_125.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `items` | `` | marks as time:kind joined with |, kind = cross or check (e.g. 2.1:cross|6.4:check or word:wrong:cross) |
| `dur` | `1.1` | seconds on screen |
| `size` | `0.42` | mark size (fraction of width) |
| `x` | `0.5` | centre x |
| `y` | `0.35` | centre y |
| `sfx` | `True` | stamp sound |

## Quick prompt usage
- By number: "Apply skill 125"
- With overrides: "Apply skill 125 with items="
- Example: "Apply skill 125 with items=word:wrong:cross|word:right:check"
- In a recipe: "Edit this video using skills 004, 015, 125" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel

