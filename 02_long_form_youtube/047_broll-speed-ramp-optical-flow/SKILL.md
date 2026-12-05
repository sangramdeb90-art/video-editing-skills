---
name: 047-broll-speed-ramp-optical-flow
description: "Skill 047: Speed ramp on a B-roll clip: 100% -> 40% slow motion -> 100%, with smooth eased transitions. Use when the user says skill 047, 'broll-speed-ramp-optical-flow', or asks to speed ramp, slow motion, slowmo, velocity."
id: "047"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["speed ramp", "slow motion", "slowmo", "velocity"]
---

# 047 · Broll Speed Ramp Optical Flow

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 66 · output: video

## Purpose & visual effect
Speed ramp on a B-roll clip: 100% -> 40% slow motion -> 100%, with smooth eased transitions. quality=flow adds motion-interpolated in-between frames (slower to render, smoother slow-mo).

## When to use
Action B-roll: a lift, a car pass, a jump, a pour.

## When to skip
Footage shot at 24/25 fps with fast motion if you can't use flow (stutters); talking clips with audio.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_047.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `low` | `0.4` | slowest speed (0.4 = 40%) |
| `at` | `0.35` | where the slow part centres (0-1 of the clip) |
| `width` | `0.35` | how long the slow part lasts (0-1) |
| `quality` | `blend` | blend (fast) or flow (motion-interpolated) |
| `mute` | `True` | drop the clip's own audio |

## Quick prompt usage
- By number: "Apply skill 047"
- With overrides: "Apply skill 047 with low=0.4"
- Example: "Apply skill 047 with low=0.3 quality=flow"
- In a recipe: "Edit this video using skills 004, 015, 047" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

