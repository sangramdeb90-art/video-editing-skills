---
name: 075-croll-subscribe-bell-reminder-sleek
description: "Skill 075: Small corner pill with a ringing bell and a 'Subscribe' button that flips to 'Subscribed' exactly when you say 'subscribe'. Use when the user says skill 075, 'croll-subscribe-bell-reminder-sleek', or asks to subscribe animation, subscribe button, bell icon."
id: "075"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["subscribe animation", "subscribe button", "bell icon"]
---

# 075 · Croll Subscribe Bell Reminder Sleek

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 82 · output: video

## Purpose & visual effect
Small corner pill with a ringing bell and a "Subscribe" button that flips to "Subscribed" exactly when you say "subscribe".

## When to use
Verbal CTAs ("subscribe for part 2"); once or twice per video.

## When to skip
In the first 30 s of the video or over important on-screen content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_075.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | time or word (default: first time you say "subscribe") |
| `dur` | `4.0` | length |
| `color` | `#FF0033` | button colour |
| `corner` | `bottom-right` | bottom-right or bottom-left |

## Quick prompt usage
- By number: "Apply skill 075"
- With overrides: "Apply skill 075 with at="
- Example: "Apply skill 075 with at=word:subscribe"
- In a recipe: "Edit this video using skills 004, 015, 075" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

