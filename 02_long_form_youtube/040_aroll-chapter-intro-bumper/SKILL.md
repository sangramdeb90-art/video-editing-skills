---
name: 040-aroll-chapter-intro-bumper
description: "Skill 040: Full-screen chapter card at each chapter start: the live video blurs behind a big chapter number and title that slide in, while your audio keeps playing. Use when the user says skill 040, 'aroll-chapter-intro-bumper', or asks to chapter cards, section intro, chapter title."
id: "040"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["chapter cards", "section intro", "chapter title"]
---

# 040 · Aroll Chapter Intro Bumper

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Full-screen chapter card at each chapter start: the live video blurs behind a big chapter number and title that slide in, while your audio keeps playing.

## When to use
Long-form with clear sections (5-12 chapters); after you have chapters.json.

## When to skip
Short videos (<6 min) or fast-paced content where a card stalls momentum.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_040.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `chapters` | `` | chapters.json path or "0:Intro|74:Grip width|..." (default <work>/chapters.json) |
| `dur` | `2.6` | card length (s) |
| `font` | `` | title font (default theme/Montserrat) |
| `accent` | `` | accent colour |
| `skip_first` | `True` | no card for chapter 1 |

## Quick prompt usage
- By number: "Apply skill 040"
- With overrides: "Apply skill 040 with chapters="
- Example: "Apply skill 040 with chapters=0:Intro|95:Why rows fail|260:The fix"
- In a recipe: "Edit this video using skills 004, 015, 040" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

