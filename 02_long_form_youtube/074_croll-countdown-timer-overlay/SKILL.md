---
name: 074-croll-countdown-timer-overlay
description: "Skill 074: Clean digital countdown (e.g. Use when the user says skill 074, 'croll-countdown-timer-overlay', or asks to countdown, rest timer, timer overlay."
id: "074"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["countdown", "rest timer", "timer overlay"]
---

# 074 · Croll Countdown Timer Overlay

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 82 · output: video

## Purpose & visual effect
Clean digital countdown (e.g. 60 s rest) with a shrinking progress ring, turning red for the last 3 seconds; optional soft end chime.

## When to use
Rest intervals, follow-along workouts, challenges, timed tasks.

## When to skip
When the countdown is not real time (edited footage) unless that is fine for the viewer.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_074.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `seconds` | `30` | countdown length |
| `start` | `1.0` | start |
| `corner` | `top-right` | top-right, top-left, center |
| `label` | `REST` | label under the digits |
| `chime` | `True` | soft ding at zero |

## Quick prompt usage
- By number: "Apply skill 074"
- With overrides: "Apply skill 074 with seconds=30"
- Example: "Apply skill 074 with seconds=60 label=PLANK"
- In a recipe: "Edit this video using skills 004, 015, 074" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

