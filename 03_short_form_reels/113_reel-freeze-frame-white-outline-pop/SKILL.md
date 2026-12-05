---
name: 113-reel-freeze-frame-white-outline-pop
description: "Skill 113: Freeze-frame moment: the picture freezes, the background darkens and blurs, and you pop forward as a white-outlined sticker (with a shutter sound), while your voice keeps going. Use when the user says skill 113, 'reel-freeze-frame-white-outline-pop', or asks to freeze frame, sticker pop, white outline."
id: "113"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["freeze frame", "sticker pop", "white outline"]
---

# 113 · Reel Freeze Frame White Outline Pop

**short-form reel (9:16)** · motion · pipeline stage 74 · output: video

## Purpose & visual effect
Freeze-frame moment: the picture freezes, the background darkens and blurs, and you pop forward as a white-outlined sticker (with a shutter sound), while your voice keeps going.

## When to use
Punchlines, "this is me after...", introducing yourself, reaction beats.

## When to skip
More than 2-3 times per reel.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_113.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | time or word (required) |
| `dur` | `1.2` | freeze length (s) |
| `outline` | `14` | outline px |
| `label` | `` | optional text above |
| `sfx` | `True` | shutter sound |

## Quick prompt usage
- By number: "Apply skill 113"
- With overrides: "Apply skill 113 with at="
- Example: "Apply skill 113 with at=word:me dur=1.5 label="ME IN 2019""
- In a recipe: "Edit this video using skills 004, 015, 113" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Transformation / Photo Comparison Reel

