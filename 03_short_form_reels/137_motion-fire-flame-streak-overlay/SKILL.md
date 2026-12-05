---
name: 137-motion-fire-flame-streak-overlay
description: "Skill 137: Procedural flames rise from the bottom of the frame (additive glow) for a 'this is fire / on fire' moment, plus a flame streak swipe across. Use when the user says skill 137, 'motion-fire-flame-streak-overlay', or asks to fire effect, flames, on fire, fire overlay."
id: "137"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["fire effect", "flames", "on fire", "fire overlay"]
---

# 137 · Motion Fire Flame Streak Overlay

**short-form reel (9:16)** · motion · pipeline stage 77 · output: video

## Purpose & visual effect
Procedural flames rise from the bottom of the frame (additive glow) for a "this is fire / on fire" moment, plus a flame streak swipe across.

## When to use
Hype moments, PRs in the gym, "this deal is fire", hot takes.

## When to skip
Serious/sad topics; overusing it.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_137.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `` | start (s/word, required) |
| `dur` | `2.0` | length |
| `end` | `` | end |
| `height` | `0.35` | flame height (fraction of frame) |
| `streak` | `True` | add the flame streak swipe |

## Quick prompt usage
- By number: "Apply skill 137"
- With overrides: "Apply skill 137 with start="
- Example: "Apply skill 137 with start=word:fire"
- In a recipe: "Edit this video using skills 004, 015, 137" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

