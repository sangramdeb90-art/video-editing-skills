---
name: 007-scene-cut-detector
description: "Skill 007: Finds hard camera cuts in raw footage (scene-change score) and splits it into one file per shot, or writes scenes.json. Use when the user says skill 007, 'scene-cut-detector', or asks to split scenes, detect cuts, shot list."
id: "007"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["split scenes", "detect cuts", "shot list"]
---

# 007 · Scene Cut Detector

**shared foundation** · A-roll (the speaker) · pipeline stage 11 · output: file

## Purpose & visual effect
Finds hard camera cuts in raw footage (scene-change score) and splits it into one file per shot, or writes scenes.json.

## When to use
Long raw dumps, screen-recorded edits, downloaded references you want shot-by-shot.

## When to skip
Single continuous takes (nothing to split).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_007.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `threshold` | `0.32` | scene-change sensitivity (0.2 = more cuts, 0.5 = fewer) |
| `min_len` | `0.8` | shortest shot (s) |
| `split` | `True` | write one file per shot |

## Quick prompt usage
- By number: "Apply skill 007"
- With overrides: "Apply skill 007 with threshold=0.32"
- Example: "Apply skill 007 with threshold=0.25"
- In a recipe: "Edit this video using skills 004, 007, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

