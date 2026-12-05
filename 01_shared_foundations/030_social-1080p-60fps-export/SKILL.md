---
name: 030-social-1080p-60fps-export
description: "Skill 030: Instagram/Shorts delivery: 1080x1920 (or 1920x1080) 60 fps, H.264 ~19 Mbps capped, light sharpening and AAC 320k so the app's re-compression keeps it crisp (a 30 s reel lands around 70 MB). Use when the user says skill 030, 'social-1080p-60fps-export', or asks to export reel, instagram export, shorts export, 60fps."
id: "030"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["export reel", "instagram export", "shorts export", "60fps"]
---

# 030 · Social 1080P 60Fps Export

**shared foundation** · A-roll (the speaker) · pipeline stage 99 · output: video

## Purpose & visual effect
Instagram/Shorts delivery: 1080x1920 (or 1920x1080) 60 fps, H.264 ~19 Mbps capped, light sharpening and AAC 320k so the app's re-compression keeps it crisp (a 30 s reel lands around 70 MB).

## When to use
Final reel / short upload.

## When to skip
Long-form YouTube (use 029).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_030.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `fps` | `60` | 60 or 30 |
| `bitrate` | `19M` | video bitrate |
| `sharpen` | `0.4` | unsharp amount (0 = off) |
| `sdr` | `True` | tone-map HDR |

## Quick prompt usage
- By number: "Apply skill 030"
- With overrides: "Apply skill 030 with fps=60"
- Example: "Apply skill 030 with fps=30"
- In a recipe: "Edit this video using skills 004, 015, 030" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: My Hinglish Fitness Reel (clean, voice untouched), Car Review & Telemetry Reel, Transformation / Photo Comparison Reel, Format 1 · Mono Gold Depth (B&W + 3D text behind you), Long Video -> Shorts

