---
name: 077-croll-timeline-era-scrubber
description: "Skill 077: Horizontal timeline from one year to another (e.g. Use when the user says skill 077, 'croll-timeline-era-scrubber', or asks to timeline, years slider, history timeline."
id: "077"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["timeline", "years slider", "history timeline"]
---

# 077 · Croll Timeline Era Scrubber

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Horizontal timeline from one year to another (e.g. 1990 -> 2026) with ticks; a glowing playhead slides along and labelled events pop up.

## When to use
History of a brand/car/fitness trend, "how it changed", personal journeys.

## When to skip
Fewer than 2 events.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_077.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `from_year` | `1990` | start year |
| `to_year` | `2026` | end year |
| `events` | `1990::Dial-up|2007::iPhone|2016::Jio|2026::Today` | year::label joined with | |
| `start` | `1.0` | start |
| `dur` | `7.0` | length |

## Quick prompt usage
- By number: "Apply skill 077"
- With overrides: "Apply skill 077 with from_year=1990"
- Example: "Apply skill 077 with from_year=2000 to_year=2025 events=2000::A|2025::B"
- In a recipe: "Edit this video using skills 004, 015, 077" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

