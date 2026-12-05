---
name: 015-loudness-normalizer-lufs
description: "Skill 015: Brings the mix to platform loudness (-14 LUFS YouTube, -11 LUFS reels) with a true-peak limiter at -1 dBTP. Use when the user says skill 015, 'loudness-normalizer-lufs', or asks to loudness, too quiet, normalize audio, lufs."
id: "015"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["loudness", "too quiet", "normalize audio", "lufs"]
---

# 015 · Loudness Normalizer Lufs

**shared foundation** · audio · pipeline stage 95 · output: video

## Purpose & visual effect
Brings the mix to platform loudness (-14 LUFS YouTube, -11 LUFS reels) with a true-peak limiter at -1 dBTP. mode=natural keeps the voice's own dynamics (one gain + limiter); mode=even evens out loud/quiet parts.

## When to use
Last audio step before export, every video.

## When to skip
Never skip; just choose natural unless levels jump around.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_015.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `target` | `0.0` | LUFS target; 0 = auto (-14 horizontal, -11 vertical) |
| `mode` | `natural` | natural or even |
| `tp` | `-1.0` | true-peak ceiling (dBTP) |

## Quick prompt usage
- By number: "Apply skill 015"
- With overrides: "Apply skill 015 with target=0.0"
- Example: "Apply skill 015 with target=-14"
- In a recipe: "Edit this video using skills 004, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, Car Review & Telemetry Reel, Transformation / Photo Comparison Reel, YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube, Long-Form Travel & Automotive Vlog, Podcast / Interview (2 people), Long Video -> Shorts

