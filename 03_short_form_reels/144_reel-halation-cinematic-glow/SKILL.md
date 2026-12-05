---
name: 144-reel-halation-cinematic-glow
description: "Skill 144: Film halation: bright highlights bleed a warm red-orange glow plus a soft bloom, for a cinematic, filmic reel. Use when the user says skill 144, 'reel-halation-cinematic-glow', or asks to halation, glow, bloom, film glow."
id: "144"
category: reel
roll_type: grade
dependencies: ["ffmpeg"]
trigger_keywords: ["halation", "glow", "bloom", "film glow"]
---

# 144 · Reel Halation Cinematic Glow

**short-form reel (9:16)** · grade · pipeline stage 57 · output: video

## Purpose & visual effect
Film halation: bright highlights bleed a warm red-orange glow plus a soft bloom, for a cinematic, filmic reel.

## When to use
Golden hour, night city lights, aesthetic/travel/car reels.

## When to skip
Flat, overcast footage (nothing to glow).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_144.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `strength` | `0.45` | glow amount 0-1 |
| `threshold` | `0.72` | highlight threshold 0-1 |
| `bloom` | `0.25` | white bloom 0-1 |

## Quick prompt usage
- By number: "Apply skill 144"
- With overrides: "Apply skill 144 with strength=0.45"
- Example: "Apply skill 144 with strength=0.6"
- In a recipe: "Edit this video using skills 004, 015, 144" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

