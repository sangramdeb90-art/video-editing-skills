---
name: 146-reel-light-leak-film-burn
description: "Skill 146: Warm light leaks and film burns that drift across the frame (screen blend), as a transition flash or a subtle ambient layer. Use when the user says skill 146, 'reel-light-leak-film-burn', or asks to light leak, film burn, lens flare transition."
id: "146"
category: reel
roll_type: grade
dependencies: ["ffmpeg"]
trigger_keywords: ["light leak", "film burn", "lens flare transition"]
---

# 146 · Reel Light Leak Film Burn

**short-form reel (9:16)** · grade · pipeline stage 58 · output: video

## Purpose & visual effect
Warm light leaks and film burns that drift across the frame (screen blend), as a transition flash or a subtle ambient layer.

## When to use
Transitions between clips, intros/outros, nostalgic, travel and wedding reels.

## When to skip
Clean tutorials.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_146.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times for burn transitions joined with | (default: whole video, subtle) |
| `dur` | `0.8` | burn length |
| `strength` | `0.55` | strength 0-1 (ambient mode uses a third of it) |
| `warm` | `True` | warm (orange) or cool (blue) |

## Quick prompt usage
- By number: "Apply skill 146"
- With overrides: "Apply skill 146 with at="
- Example: "Apply skill 146 with at=4.5|9.1"
- In a recipe: "Edit this video using skills 004, 015, 146" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

