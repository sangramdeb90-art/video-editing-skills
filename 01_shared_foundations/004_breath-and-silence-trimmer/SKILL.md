---
name: 004-breath-and-silence-trimmer
description: "Skill 004: Cuts dead air and long breaths, leaving a set amount of breathing room (padding) at every cut; never cuts inside a word. Use when the user says skill 004, 'breath-and-silence-trimmer', or asks to remove silence, cut pauses, tighten, dead air."
id: "004"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["remove silence", "cut pauses", "tighten", "dead air", "jump cut"]
---

# 004 · Breath And Silence Trimmer

**shared foundation** · audio · pipeline stage 30 · output: video

## Purpose & visual effect
Cuts dead air and long breaths, leaving a set amount of breathing room (padding) at every cut; never cuts inside a word. Word timings are re-mapped to the new timeline.

## When to use
Every talking video. Long-form: keep 250-350 ms; reels: 120-200 ms.

## When to skip
Music videos, cinematic pieces where silence is intentional, or interviews where pauses carry emotion.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_004.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `min_gap` | `0.5` | only pauses longer than this (s) are touched |
| `pad_ms` | `150` | silence kept on each side of a cut (ms) |
| `noise_db` | `-35.0` | silence threshold in dB; raise to -30 in noisy gyms |
| `dry_run` | `False` | only write the cut plan |

## Quick prompt usage
- By number: "Apply skill 004"
- With overrides: "Apply skill 004 with min_gap=0.5"
- Example: "Apply skill 004 with pad_ms=120 (reel pace)"
- In a recipe: "Edit this video using skills 004, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Car Review & Telemetry Reel, YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube, Podcast / Interview (2 people), Format 1 · Mono Gold Depth (B&W + 3D text behind you), Long Video -> Shorts

