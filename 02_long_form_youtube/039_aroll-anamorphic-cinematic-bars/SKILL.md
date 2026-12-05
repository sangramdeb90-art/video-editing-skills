---
name: 039-aroll-anamorphic-cinematic-bars
description: "Skill 039: Animated 2.39:1 letterbox bars that slide in for cinematic intros/outros or story moments and slide out after. Use when the user says skill 039, 'aroll-anamorphic-cinematic-bars', or asks to cinematic bars, letterbox, black bars, 2.39."
id: "039"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["cinematic bars", "letterbox", "black bars", "2.39"]
---

# 039 · Aroll Anamorphic Cinematic Bars

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 64 · output: video

## Purpose & visual effect
Animated 2.39:1 letterbox bars that slide in for cinematic intros/outros or story moments and slide out after.

## When to use
Cold opens, B-roll montages, emotional beats, outros.

## When to skip
Talking sections where the top of the head would be cut.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_039.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `0.0` | bars slide in at (s/word) |
| `end` | `` | bars slide out at (default start+8) |
| `ratio` | `2.39` | target aspect |
| `slide` | `0.6` | slide time (s) |

## Quick prompt usage
- By number: "Apply skill 039"
- With overrides: "Apply skill 039 with start=0.0"
- Example: "Apply skill 039 with start=0 end=12"
- In a recipe: "Edit this video using skills 004, 015, 039" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

