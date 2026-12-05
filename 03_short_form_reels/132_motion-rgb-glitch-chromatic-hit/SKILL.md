---
name: 132-motion-rgb-glitch-chromatic-hit
description: "Skill 132: A 120 ms digital glitch hit: RGB channels split, horizontal slices jump, scanlines flash, with a glitch sound. Use when the user says skill 132, 'motion-rgb-glitch-chromatic-hit', or asks to glitch, rgb split, chromatic aberration, digital glitch."
id: "132"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["glitch", "rgb split", "chromatic aberration", "digital glitch"]
---

# 132 · Motion Rgb Glitch Chromatic Hit

**short-form reel (9:16)** · motion · pipeline stage 76 · output: video

## Purpose & visual effect
A 120 ms digital glitch hit: RGB channels split, horizontal slices jump, scanlines flash, with a glitch sound.

## When to use
Transitions, "error"/"wrong" moments, tech/gaming reels, beat accents.

## When to skip
More than once every few seconds.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_132.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times/words joined with | (required) |
| `dur` | `0.12` | hit length (s) |
| `amount` | `24` | channel offset px at 1080p |
| `sfx` | `True` | glitch sound |

## Quick prompt usage
- By number: "Apply skill 132"
- With overrides: "Apply skill 132 with at="
- Example: "Apply skill 132 with at=word:error|5.5"
- In a recipe: "Edit this video using skills 004, 015, 132" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

