---
name: 124-motion-3d-card-flip-myth-fact
description: "Skill 124: A card shows 'MYTH' with the claim, then flips in 3D to 'FACT' with the truth (red side -> green side), with a whoosh. Use when the user says skill 124, 'motion-3d-card-flip-myth-fact', or asks to myth vs fact, card flip, myth busting."
id: "124"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["myth vs fact", "card flip", "myth busting"]
---

# 124 · Motion 3D Card Flip Myth Fact

**short-form reel (9:16)** · motion · pipeline stage 78 · output: video

## Purpose & visual effect
A card shows "MYTH" with the claim, then flips in 3D to "FACT" with the truth (red side -> green side), with a whoosh.

## When to use
Myth-busting reels: fitness, nutrition, finance, health.

## When to skip
When the text is longer than ~12 words per side.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_124.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `myth` | `Eating fat makes you fat` | myth text |
| `fact` | `Excess calories make you fat` | fact text |
| `start` | `` | start (s/word) |
| `flip` | `` | flip time (s/word; default start+2) |
| `dur` | `4.5` | total length |
| `y` | `0.3` | card centre height 0-1 |
| `sfx` | `True` | whoosh on flip |

## Quick prompt usage
- By number: "Apply skill 124"
- With overrides: "Apply skill 124 with myth=Eating fat makes you fat"
- Example: "Apply skill 124 with myth="Carbs are bad" fact="Carbs fuel training" start=word:myth flip=word:actually"
- In a recipe: "Edit this video using skills 004, 015, 124" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel

