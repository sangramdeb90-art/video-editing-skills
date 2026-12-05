---
name: 057-broll-split-triptych-3-panel
description: "Skill 057: Three vertical B-roll panels side by side inside the 16:9 frame, popping in one after another: shows three angles or three examples at once. Use when the user says skill 057, 'broll-split-triptych-3-panel', or asks to triptych, three panel, 3 split."
id: "057"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["triptych", "three panel", "3 split"]
---

# 057 · Broll Split Triptych 3 Panel

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 70 · output: video

## Purpose & visual effect
Three vertical B-roll panels side by side inside the 16:9 frame, popping in one after another: shows three angles or three examples at once.

## When to use
Montages, "3 ways to...", multi-angle exercise demos, travel highlights.

## When to skip
When panels need detail (each is only a third of the width).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_057.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `clips` | `` | three clips with | (this video fills missing slots) |
| `gap` | `12` | gap px |
| `bg` | `#0E0E12` | background colour |
| `stagger` | `0.25` | delay between panels (s) |

## Quick prompt usage
- By number: "Apply skill 057"
- With overrides: "Apply skill 057 with clips="
- Example: "Apply skill 057 with clips=a.mp4|b.mp4|c.mp4"
- In a recipe: "Edit this video using skills 004, 015, 057" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

