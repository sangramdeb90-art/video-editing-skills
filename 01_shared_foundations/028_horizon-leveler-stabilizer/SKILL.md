---
name: 028-horizon-leveler-stabilizer
description: "Skill 028: Stabilises shaky walking/handheld footage (two-pass vid.stab, or deshake) and straightens a tilted horizon by detecting the dominant near-horizontal lines. Use when the user says skill 028, 'horizon-leveler-stabilizer', or asks to stabilize, shaky, straighten horizon, tilted."
id: "028"
category: shared
roll_type: B-roll
dependencies: ["ffmpeg (vidstab)", "opencv-python"]
trigger_keywords: ["stabilize", "shaky", "straighten horizon", "tilted"]
---

# 028 · Horizon Leveler Stabilizer

**shared foundation** · B-roll (cutaways) · pipeline stage 59 · output: video

## Purpose & visual effect
Stabilises shaky walking/handheld footage (two-pass vid.stab, or deshake) and straightens a tilted horizon by detecting the dominant near-horizontal lines.

## When to use
Walking vlogs, handheld B-roll, tilted car/travel shots.

## When to skip
Intentional handheld energy; locked-off tripod shots.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_028.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `stabilize` | `True` | remove shake |
| `level` | `True` | auto-straighten horizon |
| `angle` | `0.0` | manual rotation in degrees (overrides auto) |
| `smooth` | `15` | stabiliser smoothing in frames (higher = floatier) |
| `zoom` | `3` | extra zoom % to hide moving borders |

## Quick prompt usage
- By number: "Apply skill 028"
- With overrides: "Apply skill 028 with stabilize=True"
- Example: "Apply skill 028 with smooth=25"
- In a recipe: "Edit this video using skills 004, 015, 028" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

