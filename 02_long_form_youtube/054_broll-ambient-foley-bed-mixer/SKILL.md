---
name: 054-broll-ambient-foley-bed-mixer
description: "Skill 054: Layers a quiet ambience bed under B-roll (gym clanks, city traffic, wind, nature) from your own file or generated in code, faded in/out per section. Use when the user says skill 054, 'broll-ambient-foley-bed-mixer', or asks to ambience, foley, room tone, background sound."
id: "054"
category: long-form
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["ambience", "foley", "room tone", "background sound"]
---

# 054 · Broll Ambient Foley Bed Mixer

**long-form YouTube (16:9)** · audio · pipeline stage 88 · output: video

## Purpose & visual effect
Layers a quiet ambience bed under B-roll (gym clanks, city traffic, wind, nature) from your own file or generated in code, faded in/out per section.

## When to use
Silent or music-only B-roll that feels empty; travel and gym sequences.

## When to skip
Under dialogue-heavy sections (keep it under B-roll windows).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_054.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `kind` | `gym` | gym, city, wind, nature, or a path to an audio file |
| `level_db` | `-28.0` | bed level |
| `windows` | `` | start-end pairs like 12-20|45-60 (default whole video) |
| `fade` | `0.8` | fade (s) |

## Quick prompt usage
- By number: "Apply skill 054"
- With overrides: "Apply skill 054 with kind=gym"
- Example: "Apply skill 054 with kind=city windows=30-42"
- In a recipe: "Edit this video using skills 004, 015, 054" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

