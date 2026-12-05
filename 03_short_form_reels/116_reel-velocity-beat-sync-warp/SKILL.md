---
name: 116-reel-velocity-beat-sync-warp
description: "Skill 116: Velocity edit: the clip speeds up between beats and slows right on each beat (smooth eased ramps), locked to the music, with the music as the soundtrack. Use when the user says skill 116, 'reel-velocity-beat-sync-warp', or asks to velocity edit, beat sync speed, speed ramp to beat."
id: "116"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["velocity edit", "beat sync speed", "speed ramp to beat"]
---

# 116 · Reel Velocity Beat Sync Warp

**short-form reel (9:16)** · motion · pipeline stage 65 · output: video

## Purpose & visual effect
Velocity edit: the clip speeds up between beats and slows right on each beat (smooth eased ramps), locked to the music, with the music as the soundtrack.

## When to use
B-roll, car, gym, dance, travel montages with music.

## When to skip
Talking clips (voice gets dropped).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_116.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `music` | `` | music track (required) |
| `fast` | `2.2` | speed between beats |
| `slow` | `0.45` | speed on the beat |
| `start` | `0.0` | where to start in the music |
| `dur` | `` | output length (default: as long as the footage lasts) |

## Quick prompt usage
- By number: "Apply skill 116"
- With overrides: "Apply skill 116 with music="
- Example: "Apply skill 116 with music=beat.mp3 fast=2.5 slow=0.4"
- In a recipe: "Edit this video using skills 004, 015, 116" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

