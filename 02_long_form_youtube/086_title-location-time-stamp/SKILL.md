---
name: 086-title-location-time-stamp
description: "Skill 086: Minimal location/time stamp like 'HYDERABAD • 06:00 AM': a thin line draws, then the text types in with wide tracking, bottom-left. Use when the user says skill 086, 'title-location-time-stamp', or asks to location stamp, time stamp, place name."
id: "086"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["location stamp", "time stamp", "place name"]
---

# 086 · Title Location Time Stamp

**long-form YouTube (16:9)** · graphics · pipeline stage 82 · output: video

## Purpose & visual effect
Minimal location/time stamp like "HYDERABAD • 06:00 AM": a thin line draws, then the text types in with wide tracking, bottom-left.

## When to use
Vlogs, travel, day-in-the-life, establishing shots.

## When to skip
Studio talking heads.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_086.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `text` | `HYDERABAD • 06:00 AM` | stamp text |
| `start` | `0.5` | start |
| `dur` | `3.5` | length |
| `corner` | `bottom-left` | bottom-left or top-left |

## Quick prompt usage
- By number: "Apply skill 086"
- With overrides: "Apply skill 086 with text=HYDERABAD • 06:00 AM"
- Example: "Apply skill 086 with text="MANALI • 5,200 FT""
- In a recipe: "Edit this video using skills 004, 015, 086" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

