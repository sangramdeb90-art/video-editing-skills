---
name: 044-aroll-emphasis-freeze-zoom
description: "Skill 044: A 0.8 s freeze on a reaction with a quick zoom toward the face (and a white flash tick), for comedic or shocking beats. Use when the user says skill 044, 'aroll-emphasis-freeze-zoom', or asks to freeze frame, reaction zoom, comedic zoom."
id: "044"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["freeze frame", "reaction zoom", "comedic zoom"]
---

# 044 · Aroll Emphasis Freeze Zoom

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 65 · output: video

## Purpose & visual effect
A 0.8 s freeze on a reaction with a quick zoom toward the face (and a white flash tick), for comedic or shocking beats. Audio keeps running.

## When to use
Funny reactions, "wait, what?" moments, surprising numbers.

## When to skip
More than 2-3 times per video.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_044.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times or word:xyz joined with | (required) |
| `dur` | `0.8` | freeze length (s) |
| `zoom` | `1.3` | zoom reached |
| `flash` | `True` | quick white flash at the start |

## Quick prompt usage
- By number: "Apply skill 044"
- With overrides: "Apply skill 044 with at="
- Example: "Apply skill 044 with at=word:wait"
- In a recipe: "Edit this video using skills 004, 015, 044" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

